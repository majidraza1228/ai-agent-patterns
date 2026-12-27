"""
Eval suite for p02 Routing — 20 labeled cases across all 5 categories.
4 cases per category: billing, shipping, returns, technical, general.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from llm_eval import EvalCase  # pip install git+https://github.com/majidraza1228/llm-eval.git

suite_id = "p02-routing-accuracy"

cases = [
    # billing
    EvalCase(id="b01", input="My invoice amount is incorrect", expected="billing"),
    EvalCase(id="b02", input="I was charged twice for the same order", expected="billing"),
    EvalCase(id="b03", input="Why is my bill higher than expected this month?", expected="billing"),
    EvalCase(id="b04", input="I need a refund for an overcharge on my account", expected="billing"),

    # shipping
    EvalCase(id="s01", input="My package hasn't arrived yet and it's been two weeks", expected="shipping"),
    EvalCase(id="s02", input="Can I change the delivery address for my order?", expected="shipping"),
    EvalCase(id="s03", input="My order shows delivered but I never received it", expected="shipping"),
    EvalCase(id="s04", input="How long does standard shipping usually take?", expected="shipping"),

    # returns
    EvalCase(id="r01", input="I want to return a product I bought last week", expected="returns"),
    EvalCase(id="r02", input="The item I received is damaged, can I send it back?", expected="returns"),
    EvalCase(id="r03", input="What is your return policy?", expected="returns"),
    EvalCase(id="r04", input="How do I get a prepaid return label?", expected="returns"),

    # technical
    EvalCase(id="t01", input="The app crashes every time I try to open it", expected="technical"),
    EvalCase(id="t02", input="I cannot log into my account even with the correct password", expected="technical"),
    EvalCase(id="t03", input="Your website is not loading properly on my browser", expected="technical"),
    EvalCase(id="t04", input="The payment button does nothing when I click it", expected="technical"),

    # general
    EvalCase(id="g01", input="What are your business hours?", expected="general"),
    EvalCase(id="g02", input="Do you have a physical store I can visit?", expected="general"),
    EvalCase(id="g03", input="How can I contact customer service?", expected="general"),
    EvalCase(id="g04", input="What payment methods do you accept?", expected="general"),
]
