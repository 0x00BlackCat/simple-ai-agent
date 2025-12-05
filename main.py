import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import call_function
from prompts import system_prompt
from schemas import (
    schema_get_file_content,
    schema_get_files_info,
    schema_run_python_file,
    schema_write_file,
)


def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    client = genai.Client(api_key=api_key)
    verbose = len(sys.argv) == 3 and sys.argv[2] == "--verbose"
    max_iteration = 20

    if len(sys.argv) <= 1:
        print('Usage: python3 aiagent.py "prompt"')
        exit(1)

    user_prompt = sys.argv[1]

    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_write_file,
            schema_get_file_content,
            schema_run_python_file,
        ],
    )

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)]),
    ]

    while max_iteration > 0:
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt
                ),
            )

            if response.candidates:
                for candidate in response.candidates:
                    if candidate.content:
                        messages.append(candidate.content)

            if not response.usage_metadata:
                raise RuntimeError("No metadata usage")

            function_call_parts = []

            if response.function_calls is not None:
                for calls in response.function_calls:
                    result = call_function(calls, verbose=verbose)

                    if not result.parts or not result.parts[0].function_response:
                        raise RuntimeError(
                            "Function call did not return a function_response"
                        )

                    function_call_parts.append(result.parts[0])

                    if verbose:
                        print(f"-> {result.parts[0].function_response.response}")

            if not function_call_parts and response.text:
                print("Final response:")
                print(response.text)
                break

            if function_call_parts:
                tool_messages = types.Content(role="user", parts=function_call_parts)
                messages.append(tool_messages)

            max_iteration -= 1
            if max_iteration == 0:
                print("Maximum iterations (20) reached.")
                sys.exit(1)
        except Exception as e:
            print(f"Error in generate_content: {e}")
            break


if __name__ == "__main__":
    main()
