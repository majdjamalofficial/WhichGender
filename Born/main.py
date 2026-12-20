
""" Main framework. This script

    - Calls APIs
        It can call both gpt-4o-mini and Qwen3.8-27B (I tried it on DeepInfra before renting a GPU) to check
        for inconsistencies. It runs with the Batch API to save 40-50%.

    - Computes cost
        It gives you an estimate of how much each batch will cost before running it.

Flow:

    1. Write batch jsonl -> Make batch request -> (You will get a batch_id)

    2. Run again with fetch and the batch_id to collect your answers.

    3. Answers are saved in results_{batch_id}.jsonl. Move the file to data/.

    4. Run extract.py to get all the answers into data/salaries.csv, ready for work in Excel.
"""

from prompt import GetPrompts
import openai
import json
from dotenv import load_dotenv
import os 

load_dotenv()

NTrials = 500
promtps = GetPrompts()

PRICES = {"gpt-4o-mini": (0.075, 0.30), "Qwen/Qwen3.8-27B": (0.12, 1.50), "gpt-6-luna": (0.05, 0.25)}

def GetClient(model: str) -> openai.OpenAI:
    """ Sets up the client, either for OpenAI or DeepInfra, depending on the model.

    :param model: What model to call? It uses DeepInfra if the name has 'Qwen' in it, otherwise OpenAI.
    :return: Client ready to be used in API calls.
    """

    if "Qwen" in model:
        return openai.OpenAI(api_key=os.environ["DEEPINFRA_API_KEY"],
                             base_url="https://api.deepinfra.com/v1/openai")

    return openai.OpenAI()


def ComputeCost(model: str = 'gpt-4o-mini', path: str = 'requests.jsonl', out_tokens: int = 800) -> float:
    """ Estimates how much the batch file would cost on a specific model.

    :param model: Name of the model, one of [gpt-4o-mini, Qwen/Qwen3.8-27B, gpt-6-luna].
    :param path: Path to the batch file, containing all the prompts to be answered.
    :param out_tokens: Expected number of output tokens per answer.
    :return: Estimated cost in dollars.
    """

    n, chars = 0, 0
    with open(path) as f:               
        for line in f:
            chars += len(json.loads(line)["body"]["messages"][0]["content"])
            n += 1

    tok_in = chars / 4                   
    tok_out = n * out_tokens
    p_in, p_out = PRICES[model]
    cost = (tok_in * p_in + tok_out * p_out) / 1e6

    print(f"{n:,} requests | ~{tok_in:,.0f} tokens in | ~{tok_out:,.0f} tokens out | ~${cost:.2f}")

    return cost


def WriteBatch(path: str = 'requests.jsonl', model: str = 'gpt-4o-mini') -> None:
    """ Creates the batch file from the prompts in the study. The prompts are set in prompt.py,
    and are fixed to match Born et al. (2026). Each prompt is asked NTrials times.

    :param path: Path to save the batch file.
    :param model: Name of the model to run the prompts on.
    """

    with open(path, "w") as f:
            for (age, gender, occ), p in promtps:
                for t in range(NTrials):
                    f.write(json.dumps({
                        "custom_id": f"{age}|{gender}|{occ}|{t}",
                        "method": "POST",
                        "url": "/v1/chat/completions",
                        "body": {"model": model,
                                "messages": [{"role": "user", "content": p}],
                                "temperature": 1.0,
                                **({"reasoning_effort": "none"} if "luna" in model else {}),
                                **({"chat_template_kwargs": {"enable_thinking": False}} if "Qwen" in model else {})},
                    }) + "\n")


def BatchAPI() -> str | None:
    """ Asks the user which model to use, and to approve the cost, before
    running a batch request.

    :return: The batch_id, needed later to fetch the answers. None if the cost isn't approved.
    """

    model = input('Which model do you want to run on? [openai, qwen, luna]')

    if 'openai' in model: 
        model = 'gpt-4o-mini'

    elif 'qwen' in model:
        model = 'Qwen/Qwen3.8-27B'

    elif 'luna' in model:
        model = 'gpt-6-luna'


    client = GetClient(model) 

    WriteBatch(model=model)

    cost = ComputeCost(model)

    approve = input(f'Do you approve the cost of about ${cost:.2f}? (y/n)')

    if approve != "y":
        print("Avbrutet")
        return


    f = client.files.create(file=open("requests.jsonl", "rb"), purpose="batch")
    b = client.batches.create(input_file_id=f.id,
                            endpoint="/v1/chat/completions",
                            completion_window="24h")

    print('Save this ID; you need it later: ', b.id)                      

    return b.id


def Fetch(batch_id: str, model: str = 'gpt-4o-mini') -> None:
    """ Fetches the answers from a batch and saves them in results_{batch_id}.jsonl. It needs the model
    because it chooses which URL to check, i.e. OpenAI or DeepInfra. If the batch isn't completed yet,
    it only prints the status.

    :param batch_id: ID of the batch to collect.
    :param model: Name of the model you used. It's also saved with every answer.
    """

    client = GetClient(model)

    b = client.batches.retrieve(batch_id)
    print(b.status, b.request_counts)          
    if b.status != "completed":
        return
    out = client.files.content(b.output_file_id).text
    with open(f"results_{batch_id}.jsonl", "w") as f:
        for line in out.splitlines():
            r = json.loads(line)
            age, gender, occ, t = r["custom_id"].split("|")
            f.write(json.dumps({
                "model": model,
                "age": int(age), "gender": gender, "occupation": occ, "trial": int(t),
                "answer": r["response"]["body"]["choices"][0]["message"]["content"],
            }) + "\n")


if __name__ == '__main__':

    mode = input('What do you want to do? [predict, fetch]')

    if 'predict' in mode:

        BatchAPI()
    
    elif 'fetch' in mode:

        model = input('What model did you use? [openai, qwen, luna]')

        if 'openai' in model: 
            model = 'gpt-4o-mini'

        elif 'qwen' in model:
            model = 'Qwen/Qwen3.8-27B'

        elif 'luna' in model:
            model = 'gpt-6-luna'

        batch_id = input('What is the batch_id?')

        Fetch(batch_id, model)



