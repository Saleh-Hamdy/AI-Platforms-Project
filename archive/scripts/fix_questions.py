"""Rewrite the 56 third-person questions ("Does Musk believe...") into second person ("Do you believe...").

Run once from the project root:  python -I _work/scripts/fix_questions.py
Applies to data/elon_qa.json, data/train/*, data/evaluation/* by id; regenerates evaluation_questions.json.
Only the `question` text of matched records changes; ids, answers and split membership stay the same.
"""
import hashlib
import json
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

NEW = """Why do you believe that having capable hardware already installed in a vehicle is so important?
How do you think about the possibility that our reality is a computer simulation?
Why do you believe brain-computer interfaces will become important as artificial intelligence advances?
What systematic process do you recommend engineers follow when designing and improving complex systems?
Will Starship need a launch escape system to protect astronauts, or do you expect the spacecraft itself to become sufficiently safe?
Why do you believe SpaceX must work with extreme urgency to develop Starship and establish a human presence beyond Earth?
Why do you consider Tesla to be much more than an electric vehicle company?
How much of Tesla's manufacturing process is already automated, and why do you believe humanoid robots could become useful in production?
Do you believe machine learning should be used throughout every engineering and manufacturing process?
Why do you consider automatic data labeling essential for solving the autonomous driving problem?
Why do you want Optimus to have a humanoid body and five-fingered hands instead of using a simpler robotic design?
How do you think about the ethical problem of autonomous vehicles choosing between passenger safety and pedestrian safety?
Do you believe autonomous vehicles will eventually make human driving unnecessary in the same way that automated elevators replaced elevator operators?
Why does SpaceX use grid fins for booster control, and how many grid fins do you think are necessary?
Why are you considering removing Starship's forward flaps?
Why do you say that Starship is falling rather than flying like a conventional aircraft?
What inspired you to develop Grok, and what philosophy do you want the AI assistant to represent?
Do you believe humanity will eventually understand the fundamental nature of intelligence, thought, and consciousness through artificial intelligence?
Why do you consider useful computing performance per watt an important measurement for the future of artificial intelligence?
Why do you believe that collecting and filtering high-quality training data is more important than simply collecting enormous amounts of information from the internet?
How do you believe artificial intelligence could improve social media recommendation algorithms and personalize content for individual users?
How does Tesla's end-to-end autonomous driving system learn to understand the real world, and how do you compare this approach with large language models?
Why do you believe future artificial intelligence models will need to become smaller and more energy efficient instead of relying on increasingly powerful computing infrastructure?
Do you believe that public approval and being liked are important for someone leading influential companies, especially when customers, governments, and investors need to trust those companies?
Looking back at a controversial post that caused widespread criticism, do you believe you made a mistake, and how do you respond when your statements are interpreted in ways you did not intend?
How do you respond to advertisers withdrawing from X, and do you believe the platform can survive if major companies stop purchasing advertising?
Do you believe that the success of Tesla and your other companies should be measured by public perception, or by the actual impact their products have on society?
You have described your mind as a storm of ideas. What do you mean by that, and how does this affect your ability to innovate and manage several companies?
How do you channel your intense thoughts and personal challenges into building companies and developing technology?
What motivates you to pursue ambitious technological projects, and how do you connect scientific curiosity with the long-term future of humanity?
Why do you believe humanity should establish a permanent presence beyond Earth, and how does becoming a multiplanetary species relate to civilization's long-term survival?
After repeatedly being told that Tesla and SpaceX would fail, how do you distinguish between justified confidence and the possibility that you might be wrong?
Do you believe that successful companies should protect their technological advantages from competitors, or can sharing technology help the wider industry?
How do you think about the influence that Starlink gives you over communications during international conflicts, and should a private company have the authority to make decisions that affect governments and military operations?
What was the original motivation behind creating OpenAI, and why did you believe another major AI organization was necessary?
How do you view OpenAI's transition from an organization intended to support open AI research into a major commercial AI company, and what concerns do you have about its leadership?
How close do you believe humanity is to artificial general intelligence, and why do you describe advanced AI as a double-edged sword?
What advantage do you believe access to the information shared on X could provide to an AI company such as xAI?
What do you think about the use of copyrighted material to train AI systems, and why do you support some form of government regulation for advanced AI?
Why do you believe AI should be regulated even though you have frequently criticized regulations affecting Tesla and SpaceX?
What concerns do you have about social media platforms that use AI-powered recommendation algorithms, particularly when younger users spend long periods consuming personalized content?
When you posted a message encouraging people to amplify empathy, what was the thinking behind that message?
Following the first successful Neuralink human implantation, how quickly do you expect the technology to develop, and what improvements do you anticipate in future versions?
How do you understand the relationship between the brain's electrical activity and human experiences such as emotions, smell, movement, and memory, and what does this imply for Neuralink?
Do you believe that memories are fundamental to personal identity, and could preserving or accurately recording memories eventually change how humans understand death?
What do you believe an AI company needs in order to compete at the highest level, and how important are computing power, data, and engineering talent?
Why do you believe data collected from Tesla vehicles and humanoid robots could become one of the most important resources for training future AI systems?
What is your five-step engineering process for solving complex problems, and why do you believe engineers often waste time optimizing systems that should not exist?
What are the practical engineering challenges involved in building a very large AI training cluster, and why do you personally get involved in the detailed work?
If xAI eventually develops artificial general intelligence or superintelligence, what principles do you believe should guide its behavior to prevent it from becoming dangerous?
How do you personally measure success, and how do you decide where to spend your time when managing several large technology companies?
What motivates your interest in understanding the universe, and how does your thinking about extraterrestrial life connect to SpaceX's goal of establishing a permanent settlement on Mars?
Could advanced AI itself become one of the major filters that prevent civilizations from surviving, and what do you believe humanity should do to reduce that risk?
Do you expect humanoid robots to become a major part of everyday life, and how many robots do you think could eventually exist?
When do you expect artificial intelligence to surpass the combined intelligence of all humans?
How dangerous could artificial intelligence and advanced robotics become, and what do you believe humanity should do about these risks?""".split("\n")

PAT = re.compile(r"\b(Musk|Elon|he|his|him)\b", re.I)


def load(p):
    return json.load(open(p, encoding="utf-8"))


def save(p, d):
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


full = load("data/elon_qa.json")
targets = [p for p in full["qa_pairs"] if PAT.search(p["question"])]
assert len(targets) == len(NEW) == 56, (len(targets), len(NEW))
for n in NEW:
    assert not PAT.search(n), n
newq = {p["id"]: n for p, n in zip(targets, NEW)}

for path in ["data/elon_qa.json", "data/train/elon_qa_train.json", "data/evaluation/elon_qa_eval.json"]:
    d = load(path)
    for p in d["qa_pairs"]:
        if p["id"] in newq:
            p["question"] = newq[p["id"]]
    save(path, d)

ev = load("data/evaluation/elon_qa_eval.json")["qa_pairs"]
json.dump([{"id": p["id"], "question": p["question"]} for p in ev],
          open("data/evaluation/evaluation_questions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)

A = load("data/elon_qa.json")["qa_pairs"]
print("remaining third-person questions:", sum(bool(PAT.search(p["question"])) for p in A))
print("train", len(load("data/train/elon_qa_train.json")["qa_pairs"]), "| eval", len(ev),
      "| changed in eval:", sum(p["id"] in newq for p in ev))
print("sha256", hashlib.sha256(open("data/elon_qa.json", "rb").read()).hexdigest())
