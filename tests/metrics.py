
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
    ContextualPrecisionMetric,
    ContextualRecallMetric,
    ContextualRelevancyMetric,
    GEval
)

from deepeval.test_case import LLMTestCaseParams

from .groq_judge import GroqJudge


# Initialize Groq evaluation model
judge = GroqJudge()


faithfulness = FaithfulnessMetric(
    threshold=0.7,
    include_reason=True,
    model=judge
)

answer_relevancy = AnswerRelevancyMetric(
    threshold=0.7,
    include_reason=True,
    model=judge
)

contextual_precision = ContextualPrecisionMetric(
    threshold=0.7,
    include_reason=True,
    model=judge
)

contextual_recall = ContextualRecallMetric(
    threshold=0.7,
    include_reason=True,
    model=judge
)

contextual_relevancy = ContextualRelevancyMetric(
    threshold=0.7,
    include_reason=True,
    model=judge
)

answer_correctness = GEval(
    name="Answer Correctness",
    criteria=(
        "Evaluate whether the actual answer is factually "
        "correct compared with the expected answer. "
        "Penalize incorrect claims, missing essential facts "
        "and unsupported assumptions."
    ),
    evaluation_params=[
        LLMTestCaseParams.INPUT,
        LLMTestCaseParams.ACTUAL_OUTPUT,
        LLMTestCaseParams.EXPECTED_OUTPUT
    ],
    threshold=0.7,
    model=judge
)


ALL_METRICS = [
    faithfulness,
    answer_relevancy,
    contextual_precision,
    contextual_recall,
    contextual_relevancy,
    answer_correctness
]
