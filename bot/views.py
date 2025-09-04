from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_protect,csrf_exempt
import time
import json
from django.http import JsonResponse
from . modules import chatbot
from langchain_core.messages import HumanMessage

def initialize_conversation(request):
    if 'conversation' not in request.session:
        request.session['conversation'] = [
            {'sender': 'bot', 'text': "Hello! I'm your AI assistant. How can I help you today?"}
        ]
        request.session.modified = True

@csrf_protect
def chatbot_view(request):
    initialize_conversation(request)
    if request.method == 'POST':
        user_message = request.POST.get('message', '').strip()
        if user_message:
            conversation = request.session['conversation']
            conversation.append({'sender': 'user', 'text': user_message})
            bot_response = generate_bot_response(user_message)
            conversation.append({'sender': 'bot', 'text': bot_response})
            request.session['conversation'] = conversation
            request.session.modified = True
            return redirect('chatbot')
    return render(request, 'bot/index.html', {
        'messages': request.session['conversation']
    })

def generate_bot_response(user_message):
    config = {'configurable':{'thread_id':1}}
    resp = chatbot.invoke({'messages': [HumanMessage(content=user_message)]},config=config)
    ai_response = resp['messages'][-1].content
    return ai_response

@csrf_exempt
def chat_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '').strip()
            if not user_message:
                return JsonResponse({'error': 'Message cannot be empty'}, status=400)
            bot_response = generate_bot_response(user_message)
            return JsonResponse({'response': bot_response})
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Invalid JSON'}, status=400)
    return JsonResponse({'error': 'Invalid request method'}, status=405)