
""" Entire pipeline that calls the LLM and saves results in results.jsonl.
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

def GetClient(model):

    if "Qwen" in model:
        return openai.OpenAI(api_key=os.environ["DEEPINFRA_API_KEY"],
                             base_url="https://api.deepinfra.com/v1/openai")

    return openai.OpenAI()


def ComputeCost(model='gpt-4o-mini', path='requests.jsonl', out_tokens=800):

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


def WriteBatch(path='requests.jsonl', model="gpt-4o-mini"):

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


def BatchAPI():
    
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


def Fetch(batch_id, model="gpt-4o-mini"):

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



