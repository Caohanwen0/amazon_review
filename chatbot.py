import os
chatgpt_api = os.getenv("OPENAI_API_KEY")

import openai
import requests, json

class ChatBot:
    def __init__(self, initial_prompt = "", api_key = chatgpt_api, official = False, chatgpt4 = False):
        self.api_key = api_key
        openai.api_key = api_key
        
        self.messages = [ {"role": "system", "content":  
                    initial_prompt} ] 
    
    def get_result(self, prompt, remember_history = False):
        message = {"role": "user", "content": prompt},
        if remember_history:
            chat = openai.ChatCompletion.create( 
                    model="gpt-3.5-turbo", messages= self.messages 
                ) 
            reply = chat.choices[0].message.content 
            self.messages.append({"role": "assistant", "content": reply}) 
            return reply
        else:
            messages = [ {"role": "system", "content":  
                    "You are a intelligent assistant."} ,{"role": "user", "content": prompt}]
            assert messages is not None
            chat = openai.ChatCompletion.create( 
                    model="gpt-3.5-turbo", messages = messages
                ) 
            reply = chat.choices[0].message.content 
            return reply
        
    def interative_mode():
        messages = [ {"role": "system", "content":  
                    "You are a intelligent assistant."} ] 
        while True: 
            message = input("User : ") 
            if message: 
                messages.append( 
                    {"role": "user", "content": message}, 
                ) 
                chat = openai.ChatCompletion.create( 
                    model="gpt-3.5-turbo", messages=messages 
        ) 
            reply = chat.choices[0].message.content 
            print(f"ChatGPT: {reply}") 
            messages.append({"role": "assistant", "content": reply}) 
            
class UnofficialChatBot:
    def __init__(self, api_key = unofficial_api_key):
        self.api_key = api_key
        self.url = "https://api.chatanywhere.com.cn/v1/chat/completions"
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'User-Agent': 'Apifox/1.0.0 (https://apifox.com)',
            'Content-Type': 'application/json'
            }
    def get_result(self, prompt, use_gpt4 = False):
        if not use_gpt4:
            payload = json.dumps({
                "model": "gpt-3.5-turbo",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            })
            response = requests.request("POST", self.url, headers=self.headers, data=payload)

            js = json.loads(response.text)
            return js['choices'][0]['message']['content']
        else:
            payload = json.dumps({
                "model": "gpt-4.0-turbo",
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            })
            response = requests.request("POST", self.url, headers=self.headers, data=payload)
            js = json.loads(response.text)
            return js['choices'][0]['message']['content']
    
from zhipuai import ZhipuAI

class ZhipuBot:
    def __init__(self,initial_prompt = None, remember_history = False):
        self.client = ZhipuAI(api_key= ZHIPU_API_KEY)
        self.chat_history = []
        self.remember_history = remember_history
        self.initial_prompt = initial_prompt
        if initial_prompt:
            self.chat_history.append({"role": "user", "content": initial_prompt})
            
    def _append_user_input(self, prompt):
        self.chat_history.append({"role": "user", "content": prompt})   

    
    def get_result(self, prompt):
        self._append_user_input(prompt)
 
        response = self.client.chat.completions.create(
            model = "glm-4",
            messages= self.chat_history,
            # messages = self.chat_history,
        )
        
        # parse the response to extract key information
        response_text = response.choices[0].message.content
        if self.remember_history:
            self.chat_history.append({"role": "assistant", "content": response_text})
        else:
            self.chat_history = []
            self.chat_history.append({"role":"assistant", "content": self.initial_prompt})
        return response_text
        
import openai

class OpenAIBot:
    def __init__(self, initial_prompt = "", api_key = chatgpt_api,chatgpt4 = False,remember_history = False):
        self.api_key = api_key
        openai.api_key = api_key
        self.initial_prompt = initial_prompt
        self.messages = [ {"role": "system", "content":  
                    initial_prompt} ]
        self.remember_history = remember_history 
    
    def get_result(self, prompt):
        message = {"role": "user", "content": prompt},
        if self.remember_history:
            self.message.append(message)
            chat = openai.ChatCompletion.create( 
                    model="gpt-3.5-turbo", messages= self.messages 
                ) 
            reply = chat.choices[0].message.content 
            self.messages.append({"role": "assistant", "content": reply}) 
            return reply
        else:
            self.messages = [ {"role": "system", "content":self.initial_prompt + prompt} ]
            chat = openai.ChatCompletion.create( 
                    model="gpt-3.5-turbo", messages = self.messages
                ) 
            reply = chat.choices[0].message.content 
            return reply
        
    def interative_mode():
        messages = [ {"role": "system", "content":  
                    "You are a intelligent assistant."} ] 
        while True: 
            message = input("User : ") 
            if message: 
                messages.append( 
                    {"role": "user", "content": message}, 
                ) 
                chat = openai.ChatCompletion.create( 
                    model="gpt-3.5-turbo", messages=messages 
                ) 
            reply = chat.choices[0].message.content 
            print(f"ChatGPT: {reply}") 
            messages.append({"role": "assistant", "content": reply}) 
                

        
if __name__ == "__main__":
    bot = OpenAIBot(initial_prompt="Give me a random integer.No smaller than 5.")
    print(bot.get_result("No larger than 10."))