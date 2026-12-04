
import json
import os

from groq import Groq, AsyncGroq
from dotenv import load_dotenv
from pydantic import BaseModel

from deepeval.models import DeepEvalBaseLLM


load_dotenv()


class GroqJudge(DeepEvalBaseLLM):

    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")

        self.model_name = os.getenv(
            "GROQ_EVAL_MODEL",
            "openai/gpt-oss-20b"
        )

        if not self.api_key:
            raise ValueError("GROQ_API_KEY is missing from .env")

        self.client = Groq(api_key=self.api_key)
        self.async_client = AsyncGroq(api_key=self.api_key)

    def load_model(self):
        return self.client

    def get_model_name(self):
        return self.model_name

    def generate(
        self,
        prompt: str,
        schema: BaseModel = None
    ):

        if schema is not None:
            prompt += (
                "\n\nReturn a valid JSON object matching "
                "this JSON schema exactly:\n"
                + json.dumps(schema.model_json_schema())
            )

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict and objective LLM "
                        "evaluation judge. Follow the requested "
                        "evaluation instructions carefully."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            response_format={"type": "json_object"} if schema else {"type": "text"}
        )

        output = response.choices[0].message.content

        if schema is not None:
            try:
                return schema.model_validate_json(output)
            except Exception:
                # Attempt to recover JSON if the model
                # adds surrounding text.
                start = output.find("{")
                end = output.rfind("}")

                if start == -1 or end == -1:
                    raise ValueError(
                        f"Groq did not return valid JSON: {output}"
                    )

                return schema.model_validate_json(
                    output[start:end + 1]
                )

        return output

    async def a_generate(
        self,
        prompt: str,
        schema: BaseModel = None
    ):

        if schema is not None:
            prompt += (
                "\n\nReturn a valid JSON object matching "
                "this JSON schema exactly:\n"
                + json.dumps(schema.model_json_schema())
            )

        response = await self.async_client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a strict and objective LLM "
                        "evaluation judge. Follow the requested "
                        "evaluation instructions carefully."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0,
            response_format={"type": "json_object"} if schema else {"type": "text"}
        )

        output = response.choices[0].message.content

        if schema is not None:
            try:
                return schema.model_validate_json(output)
            except Exception:
                start = output.find("{")
                end = output.rfind("}")

                if start == -1 or end == -1:
                    raise ValueError(
                        f"Groq did not return valid JSON: {output}"
                    )

                return schema.model_validate_json(
                    output[start:end + 1]
                )

        return output
