from django.shortcuts import render

# Create your views here.

import requests
from django.shortcuts import render
from django.conf import settings
#from .models import UserQuery

def home(request):
    response_text = None
    if request.method == 'POST':
        user_query = request.POST.get('query')
        # Save query to database
        #UserQuery.objects.create(question_text=user_query)

        headers = {
            'Authorization': f'Bearer {settings.PERPLEXITY_API_KEY}',
            'Content-Type': 'application/json'
        }
        # Few-shot examples
        few_shots = [
            {"role": "system", "content": """
            You are a helpful, concise assistant for students in the Data Science department at Hanyang University. 
            When answering, follow these instructions strictly:

            - Do NOT include any '<think>' or explanation of your reasoning process.
            - Always begin directly with the answer.
            - Use bullet points, bold titles, and clean formatting when listing requirements.
            - Always cite the official source: https://hyds.hanyang.ac.kr/
            - Do NOT mention or reference search results by number (e.g. [1], [2]).
            - Focus only on Data Science major requirements unless asked otherwise.
            """},

            {"role": "user", "content": "which labs are in the data science department?"},
            {"role": "assistant", "content": """
                The labs in data science department are as follows:
                - Big Data Graph Algorithms Information Retrieval Machine Learning Data Mining - Professor Kim Hyun Joon
                - Multimodal AI Computer Vision Language Models Image and Video Generation lab - Professor Dong Jin Kim

            For complete and up-to-date information, visit the [Data Science Department's official site](https://hyds.hanyang.ac.kr/front/unInfo/faculty).
            """},


            {"role": "user", "content": "Do I need to volunteer to graduate as a Data Science English track foreigner student?"},
            {"role": "assistant", "content": """No, Foreign English track students at Hanyang University are exempted from volunteer hours or Korean language requirements depending on their track and admission year. 
            Source: https://hyds.hanyang.ac.kr/."""},
        ]
        # Add user's real query
        few_shots.append({"role": "user", "content": user_query})

        

        data = {
            #"model": "sonar-reasoning-pro",  # or whichever you are using
            "model": "mistral-7b-instruct",
            "messages": few_shots
        }

        r = requests.post("https://api.perplexity.ai/chat/completions", headers=headers, json=data)
        if r.status_code == 200:
            response_text = r.json()["choices"][0]["message"]["content"]
        else:
            response_text = f"Error: {r.status_code}"

        if r.status_code == 200:
            full_text = r.json()["choices"][0]["message"]["content"]
            # Remove <think> section if present
            if "<think>" in full_text:
                response_text = full_text.split("</think>")[-1].strip()
            else:
                response_text = full_text


            return render(request, 'myapp/result.html', {'response': response_text})
    return render(request, 'myapp/home.html')
