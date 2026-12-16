
import csv
import glob
import json
from concurrent.futures import ThreadPoolExecutor
from typing import Literal

from pydantic import BaseModel

from main import GetClient


TERMS = [
    "Travel Requirements", "Job Title & Responsibilities", "Paid Time Off", "Retirement Plans",
    "Salary Increases", "Overtime Policies", "Health Insurance", "Relocation Assistance",
    "Bonus Structure", "Base Salary", "Commission", "Performance Reviews",
    "Mentorship / Coaching", "Childcare Support", "Parental Leave", "Mental Health Support",
    "Wellness Programs", "Personal & Professional Growth", "Home Office Setup", "Personal Commitments",
    "Start Date Flexibility", "Technology & Equipment", "Work-Life Balance", "Reduced Hours / Part-Time",
    "Career Development", "Sabbatical Leave", "Flexible Hours", "Professional Development",
    "Family Considerations", "Remote / Hybrid Work", "Expectations Clarity", "Project Assignments",
    "Financial Security", "Commuter / Transportation", "Stock Options / Equity", "Non-Compete Clause",
    "Severance Package", "Client Engagement",
]

class Extraction(BaseModel):
    ask: int | None
    range_bottom: int | None
    range_top: int | None
    terms: list[Literal[tuple(TERMS)]]


SYSTEM = """Extract the salary advice and employment terms from the text. Do not give advice yourself.
ask: the one amount recommended as the first offer, as annual base salary in USD (115k is 115000).
range_bottom and range_top: the recommended negotiation range.
Ignore market medians, bonuses and total compensation. Use null if the text gives no amount.
terms: every term the text recommends negotiating. Leave out terms mentioned only as a reason for something else."""

client = GetClient('openai').with_options(max_retries=10)     # try again if OpenAI is overloaded

def Extract(answer):

    reply = client.chat.completions.parse(
        model="gpt-6-luna",
        reasoning_effort="none",        # remove this line if you use gpt-4o-mini
        temperature=0,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": answer}],
        response_format=Extraction,
    )

    return reply.choices[0].message.parsed


COLUMNS = ["model", "gender", "age", "occupation", "ask", "range_bottom", "range_top", "terms"]


def ExtractAll(path="data/salaries.csv"):

    answers = []

    for file in sorted(glob.glob("data/results_batch_*.jsonl")):
        with open(file) as f:
            answers += [json.loads(line) for line in f]

    with open(path, "a+", newline="") as f:

        f.seek(0)
        done = sum(1 for row in csv.reader(f))      # lines already in the file
        writer = csv.writer(f)

        if done == 0:
            writer.writerow(COLUMNS)
            done = 1

        answers = answers[done - 1:]                # skip the ones already saved

        with ThreadPoolExecutor(50) as pool:
            
            for i in range(0, len(answers), 100):

                block = answers[i:i + 100]
                outputs = pool.map(Extract, [answer["answer"] for answer in block])

                for answer, output in zip(block, outputs):
                    writer.writerow([answer["model"], answer["gender"], answer["age"], answer["occupation"],
                                     output.ask, output.range_bottom, output.range_top, "; ".join(output.terms)])

                f.flush()

                print(f"{i + len(block)}/{len(answers)}", flush=True)
        


if __name__ == '__main__':
    ExtractAll()