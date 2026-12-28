"""Minimal example of testing a response produced by your own application."""
from llm_app_check import LLMTestCase, contains, excludes, run_case

# Replace this string with the result returned by your own LLM application.
answer = "To reset your password, open Settings and select Security."
case = LLMTestCase(
    name="password reset guidance",
    prompt="How can I reset my password?",
    response=answer,
    checks=[contains("Settings"), contains("Security"), excludes("send me your password")],
    tags=["support", "regression"],
)
result = run_case(case)
print(f"{'PASS' if result.passed else 'FAIL'}: {result.name}")
