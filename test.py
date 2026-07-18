from openai import OpenAI
import os
from dotenv import load_dotenv


load_dotenv()


OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set")


client = OpenAI(api_key=OPENAI_API_KEY)




if __name__ == "__main__":
    
    response = client.responses.create(
        model="gpt-5.4-nano",
        input="what is the date of today ?"
    )
    
    print(response.output_text)