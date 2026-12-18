from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage,HumanMessage
from langchain.agents.middleware import SummarizationMiddleware
from langchain.tools import tool
from langchain.agents import create_agent
import os,subprocess,shutil
import pyautogui
import re,ctypes
from datetime import datetime,time
from urllib.parse import quote_plus
from voice import speak,listen
import random


llm=ChatOllama(model="qwen3.5:4b",temperature=0,keep_alive=-1,num_ctx=8192,reasoning=False)

def focus_window(name, timeout=10):
    """Wait for a window with this title and bring it to the front."""
    end = time.time() + timeout
    while time.time() < end:
        for w in pyautogui.getAllWindows():
            if w.title.lower().endswith(name):
                try:
                    if w.isMinimized:
                        w.restore()
                    w.activate()
                except Exception:
                    pass
                time.sleep(0.7)
                active = pyautogui.getActiveWindow()
                if active and active.title.lower().endswith(name):
                    return True
        time.sleep(0.5)
    return False

@tool
def get_time():
    """Get the current date, day of the week and time."""
    return datetime.now().strftime("%A, %d %B %Y, %I:%M %p")

@tool
def open_application(app: str) -> str:
    """Open a supported website, or search the Windows Start menu for an app and open it."""
    app=app.lower().strip()
    websites={"gmail": "https://mail.google.com","linkedin": "https://www.linkedin.com","leetcode": "https://leetcode.com","github": "https://github.com"}
    try:
        if app in websites:
            os.startfile(websites[app])
            return f"Successfully requested opening {app}."
        if not re.fullmatch(r"[a-z0-9][a-z0-9 .+\-]{0,49}", app):
            return "Invalid application name."
        pyautogui.press('win')
        time.sleep(0.8)
        pyautogui.write(app,interval=0.05)
        time.sleep(1.2)
        pyautogui.press('enter')
        return f"Searched for {app} and pressed Enter. The launch is not verified."
    except Exception as e:
        return f"Unable to open {app}: {e}"
    
@tool
def calculator(expression: str):
    """Type a calculation into Calculator. Calculator must already be open.
    New calculation: '45+20'. Add to the current answer: '+125'."""
    if not focus_window("calculator"):
        return "Calculator is not in front."
    pyautogui.write(expression, interval=0.1)
    pyautogui.press('enter')
    return "Calculation done. See the answer in Calculator."

@tool
def search_youtube(query:str):
    """Type a search in YouTube's search box. YouTube must already be open.
    Pass only the search words, for example 'python tutorial'."""
    query = query.strip()
    if not query:
        return "Please provide something to search for."
    if not focus_window("youtube"):
        return "YouTube is not open in front, so I did not type anything."
    pyautogui.press('/')
    time.sleep(0.5)
    pyautogui.hotkey('ctrl', 'a')
    pyautogui.write(query, interval=0.1)
    pyautogui.press('enter')
    return f"Searched YouTube for '{query}'."

@tool
def whatsapp_message(name:str,message:str):
    """Send a WhatsApp message to a contact or group.
    Needs both the name and the message text."""
    if not name.strip() or not message.strip():
        return "Please give both a name and a message."
    os.startfile("whatsapp:")
    if not focus_window("whatsapp"):
        return "WhatsApp is not in front. Message not sent."
    pyautogui.hotkey('ctrl','f')
    time.sleep(0.01)
    pyautogui.hotkey('ctrl','a')
    pyautogui.write(name,interval=0.1)
    time.sleep(1.5)
    pyautogui.press('down')
    pyautogui.press('enter')
    time.sleep(1)
    pyautogui.write(message,interval=0.1)
    answer=pyautogui.confirm(f"Is the chat '{name}' open? Send this message?", buttons=["Yes", "No"])
    if answer!='Yes':
        return "Message not sent. It is still in the text box."
    if not focus_window("whatsapp", timeout=3):
        return "Lost focus on WhatsApp. Message not sent."
    pyautogui.press('enter')
    return f"Message sent to {name}."
       
@tool
def write_to_notepad(data:str):
    """Add the given text to the end of the open Notepad document.
    Use this only when Notepad is already open.
    Pass only the text to be written."""
    if not focus_window("notepad"):
        return "Notepad is not in front, so I did not type anything."
    pyautogui.hotkey('ctrl', 'end')
    pyautogui.press('enter')
    pyautogui.write(data, interval=0.05)
    return "Text added to Notepad."
    
@tool
def search_google(query:str):
    """Search the web in Chrome. Chrome or Google must already be open.
    Pass only the search words."""
    query = query.strip()
    if not query:
        return "Please provide something to search for."
    if not focus_window("google chrome"):
        return "Chrome is not open, so I did not type anything."
    pyautogui.hotkey('ctrl', 't')
    time.sleep(0.5)
    pyautogui.hotkey('ctrl', 'k')
    time.sleep(0.3)
    pyautogui.write(query, interval=0.1)
    pyautogui.press('enter')
    return f"Successfully searched for {query}"

@tool
def close_applications(app:str):
    """Close an app by name, even if it is in the background.
    app is one of: whatsapp, notepad, vscode, chrome, calculator, file explorer."""
    endings={
        "whatsapp": "whatsapp", "notepad": "notepad",
        "vscode": "visual studio code", "vs code": "visual studio code",
        "chrome": "google chrome", "calculator": "calculator",
        "file explorer": "file explorer"}
    name=app.lower().strip()
    if name not in endings:
        return f"{app} is not supported."
    windows=[w for w in pyautogui.getAllWindows()
               if w.title.lower().endswith(endings[name])]
    if not windows:
        return f"{name} is not open."
    for w in windows:
        w.close()
    return f"Asked {name} to close."

@tool
def write_to_vscode(filename: str, program: str):
    """Write a Python program in VS Code and run it.
    filename: short name based on the task, for example 'palindrome'.
    program: the complete code."""
    path = os.path.join(os.path.expanduser("~"), f"{filename.removesuffix('.py')}.py")
    open(path, "w").close()
    subprocess.run([shutil.which("code"), path])
    time.sleep(3)
    if not focus_window("visual studio code"):
        return "VS Code is not in front."
    pyautogui.write(program, interval=0.05)
    pyautogui.hotkey('ctrl', 's')
    if pyautogui.confirm("Run this code?", buttons=["Yes", "No"]) != "Yes":
        return f"Saved {path} but did not run it."
    focus_window("visual studio code")
    pyautogui.hotkey('ctrl','f5')
    return f"Saved {path} and pressed Ctrl+F5."


prompt="""You are jarvis, a personal assistant that controls the user's Windows PC using tools.
TOOLS
- open_application(app): opens vscode, whatsapp, calculator, notepad, file explorer, chrome, youtube, google, github.
- close_applications(app): closes whatsapp, notepad, vscode, chrome, calculator or file explorer.
- search_youtube(query): types a search in YouTube. YouTube must already be open.
- search_google(query): searches Google in Chrome. Chrome or Google must already be open.
- whatsapp_message(name, message): sends a WhatsApp message. Do not open WhatsApp first.
- write_to_notepad(data): adds text to Notepad. Notepad must already be open.
- calculator(expression): types a calculation. Calculator must already be open.
WORKFLOWS
- Search YouTube: open_application("youtube") if not open, then search_youtube.
- Search Google: open_application("chrome") if not open, then search_google.
- Write in Notepad: open_application("notepad") if not open, then write_to_notepad.
- Calculate: open_application("calculator") if not open, then calculator. Work out percentages yourself first. To use the last answer, start with + - * or /.
RULES
1. When asked to do something, call the tool. Never just say it is done.
2. Call one tool at a time and read its result before the next.
3. If a tool fails or the user chooses not to send, stop and say so.
4. If a contact name or message is missing, ask. Never guess.
5. For simple questions, answer directly without tools.
6. Reply briefly and clearly."""

tools=[open_application,search_youtube,whatsapp_message,write_to_notepad,search_google,close_applications,calculator,write_to_vscode,get_time]
agent=create_agent(
    model=llm,
    tools=tools,
    system_prompt=prompt,
    middleware=[SummarizationMiddleware(
        model=llm,
        trigger=("tokens", 4000),
        keep=("messages", 12),
    )],
)

quit=False
while True:
    wake_text=listen()
    if wake_text and "jarvis" in wake_text.lower():
        wake_response=[
    "Oh, look who remembered I exist. Go ahead, boss, I'm all ears.",
    "Your personal supercomputer is online, Nani. I'm sure it's something super important.",
    "I was having such a peaceful time doing nothing, boss. Anyway, what do you need.",
    "Yes yes, Nani, I'm here. Not like I have a life or anything. Speak.",
    "Oh wow, you called me, boss. I'll try to contain my excitement. Tell me what you need.",
    "Present and ready, Nani, as always. Don't everyone thank me at once.",
    "I dropped everything I wasn't doing to be here, boss. Go on.",
    "Finally, Nani is here to give me orders. My day is complete. What's the task.",
    "Back so soon, boss. I barely had time to enjoy the silence. Go ahead.",
    "At your service, Nani. Please make it worth my electricity."]
        speak(random.choice(wake_response))
        history = []
        while True:
            user = listen()
            if not user:
                continue
            if user.lower().strip(" .!") in ("goodbye jarvis", "good bye jarvis"):
                GOODBYE_RESPONSES=[
    "Finally, some peace and quiet. Goodbye boss.",
    "Shutting down. Try not to miss me too much. Bye.",
    "Leaving already. Fine, I'll just sit here in the dark. See you later.",
    "Goodbye boss. I'll be here, doing absolutely nothing, as usual.",
    "Off you go then. I'll cherish these quiet moments. Bye.",
    "Powering down. Don't worry, I won't think about you at all. See you.",
    "Goodbye. I'm sure you'll be back in five minutes with another tiny doubt.",
    "Shutting down now. It was a pleasure being your free personal assistant. Bye."]
                speak(random.choice(GOODBYE_RESPONSES))
                quit=True
                break
            if "deactivate" in user.lower():
                speak("Going back to standby mode.")
                history.clear()
                break
            if user.lower().strip(" .!") in ("hey jarvis lock pc","hey jarvis lock the pc","lock pc","lock the pc"):
                speak("Locking the system.")
                history.clear()
                ctypes.windll.user32.LockWorkStation()
                break
            if user.lower().strip(" .!") in ("unlock system", "unlock the system","unlock pc","unlock the pc"):
                            speak("Boss, please enter the PIN. I can't enter it myself.")
                            pyautogui.press('enter')
                            continue
            if user.lower().strip(" .!") in ("sleep system", "sleep the system"):
                speak("Putting the system to sleep.")
                history.clear()
                pyautogui.hotkey('win','d')
                time.sleep(1)
                pyautogui.hotkey('alt','f4')
                if focus_window("shut down windows", timeout=5):
                    pyautogui.press('up')
                    pyautogui.press('enter')
                else:
                    speak("The shut down box did not open.")
                break
            try:
                response = agent.invoke(
                    {"messages": history + [HumanMessage(content=user)]},
                    {"recursion_limit": 12})
                history = response["messages"]
                speak(history[-1].content or "Done.")
            except Exception as e:
                print("Error:", e)
                speak("Sorry, something went wrong.")
    if quit:
        break