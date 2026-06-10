#!/usr/bin/env python3
"""
Voice Control System - Control your computer with voice commands
Features: Close all apps, open apps, volume control, and more
"""

import speech_recognition as sr
import pyttsx3
import subprocess
import os
import sys
import platform

class VoiceController:
    def __init__(self):
        # Initialize speech recognizer
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Initialize text-to-speech engine
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 1.0)
        
        # Define voice commands and their actions
        self.commands = {
            'close all': self.close_all_apps,
            'close everything': self.close_all_apps,
            'close all apps': self.close_all_apps,
            'close all applications': self.close_all_apps,
            'open calculator': lambda: self.open_app('calculator'),
            'open notepad': lambda: self.open_app('notepad'),
            'open browser': lambda: self.open_app('browser'),
            'open chrome': lambda: self.open_app('chrome'),
            'open firefox': lambda: self.open_app('firefox'),
            'open terminal': lambda: self.open_app('terminal'),
            'open command prompt': lambda: self.open_app('cmd'),
            'volume up': self.volume_up,
            'volume down': self.volume_down,
            'mute': self.mute_volume,
            'unmute': self.unmute_volume,
            'minimize all': self.minimize_all,
            'show desktop': self.minimize_all,
            'lock screen': self.lock_screen,
            'sleep': self.sleep_mode,
            'shut down': self.shutdown_system,
            'restart': self.restart_system,
            'what time is it': self.tell_time,
            'what date is it': self.tell_date,
            'help': self.show_help,
            'exit': self.exit_program,
            'quit': self.exit_program,
            'stop': self.exit_program,
        }
        
        print("🎤 Voice Controller Initialized")
        print("Say 'help' to see available commands")
        print("-" * 50)
    
    def speak(self, text):
        """Convert text to speech"""
        print(f"🤖 {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen(self):
        """Listen for voice input"""
        try:
            with self.microphone as source:
                print("👂 Listening...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                
            print("🔄 Processing...")
            command = self.recognizer.recognize_google(audio).lower()
            print(f"🗣️ You said: '{command}'")
            return command
            
        except sr.WaitTimeoutError:
            print("⏱️ No speech detected")
            return None
        except sr.UnknownValueError:
            print("❓ Could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Error: {e}")
            return None
    
    def close_all_apps(self):
        """Close all open applications"""
        self.speak("Closing all applications...")
        system = platform.system()
        
        try:
            if system == "Windows":
                # Close all windows except essential system processes
                subprocess.run(['taskkill', '/F', '/FI', 'WINDOWTITLE ne*'], 
                             capture_output=True)
                self.speak("All applications closed")
                
            elif system == "Darwin":  # macOS
                # Get list of running apps and quit them
                result = subprocess.run(['osascript', '-e', 
                    'tell application "System Events" to set appList to name of every process whose background only is false'],
                    capture_output=True, text=True)
                apps = [app.strip() for app in result.stdout.split(',') if app.strip()]
                
                for app in apps:
                    if app not in ['Finder', 'System Events']:
                        subprocess.run(['osascript', '-e', f'tell application "{app}" to quit'],
                                     capture_output=True)
                self.speak("All applications closed")
                
            elif system == "Linux":
                # Close common application windows
                subprocess.run(['pkill', '-9', '-f', '.*'], capture_output=True)
                self.speak("All applications closed")
                
        except Exception as e:
            self.speak(f"Error closing applications: {str(e)}")
    
    def open_app(self, app_name):
        """Open specified application"""
        system = platform.system()
        
        apps = {
            'calculator': {'Windows': 'calc', 'Darwin': 'Calculator', 'Linux': 'gnome-calculator'},
            'notepad': {'Windows': 'notepad', 'Darwin': 'TextEdit', 'Linux': 'gedit'},
            'browser': {'Windows': 'start chrome', 'Darwin': 'open -a Safari', 'Linux': 'google-chrome'},
            'chrome': {'Windows': 'start chrome', 'Darwin': 'open -a Google\\ Chrome', 'Linux': 'google-chrome'},
            'firefox': {'Windows': 'start firefox', 'Darwin': 'open -a Firefox', 'Linux': 'firefox'},
            'terminal': {'Windows': 'start cmd', 'Darwin': 'open -a Terminal', 'Linux': 'gnome-terminal'},
            'cmd': {'Windows': 'cmd', 'Darwin': 'open -a Terminal', 'Linux': 'gnome-terminal'},
        }
        
        try:
            if app_name in apps:
                cmd = apps[app_name].get(system, '')
                if cmd:
                    if system == "Windows":
                        os.system(cmd)
                    else:
                        subprocess.Popen(cmd.split(), shell=False)
                    self.speak(f"Opening {app_name}")
                else:
                    self.speak(f"Sorry, {app_name} is not supported on your system")
            else:
                self.speak(f"Sorry, I don't know how to open {app_name}")
        except Exception as e:
            self.speak(f"Error opening {app_name}: {str(e)}")
    
    def volume_up(self):
        """Increase system volume"""
        try:
            system = platform.system()
            if system == "Windows":
                import pyautogui
                pyautogui.press('volumeup')
            elif system == "Darwin":
                subprocess.run(['osascript', '-e', 'set volume output volume (output volume of (get volume settings) + 10)'])
            elif system == "Linux":
                subprocess.run(['amixer', '-D', 'pulse', 'sset', 'Master', '10%+'], capture_output=True)
            self.speak("Volume increased")
        except Exception as e:
            self.speak(f"Error adjusting volume: {str(e)}")
    
    def volume_down(self):
        """Decrease system volume"""
        try:
            system = platform.system()
            if system == "Windows":
                import pyautogui
                pyautogui.press('volumedown')
            elif system == "Darwin":
                subprocess.run(['osascript', '-e', 'set volume output volume (output volume of (get volume settings) - 10)'])
            elif system == "Linux":
                subprocess.run(['amixer', '-D', 'pulse', 'sset', 'Master', '10%-'], capture_output=True)
            self.speak("Volume decreased")
        except Exception as e:
            self.speak(f"Error adjusting volume: {str(e)}")
    
    def mute_volume(self):
        """Mute system volume"""
        try:
            system = platform.system()
            if system == "Windows":
                import pyautogui
                pyautogui.press('volumemute')
            elif system == "Darwin":
                subprocess.run(['osascript', '-e', 'set volume output muted true'])
            elif system == "Linux":
                subprocess.run(['amixer', '-D', 'pulse', 'set', 'Master', 'mute'], capture_output=True)
            self.speak("Volume muted")
        except Exception as e:
            self.speak(f"Error muting volume: {str(e)}")
    
    def unmute_volume(self):
        """Unmute system volume"""
        try:
            system = platform.system()
            if system == "Windows":
                import pyautogui
                pyautogui.press('volumemute')
            elif system == "Darwin":
                subprocess.run(['osascript', '-e', 'set volume output muted false'])
            elif system == "Linux":
                subprocess.run(['amixer', '-D', 'pulse', 'set', 'Master', 'unmute'], capture_output=True)
            self.speak("Volume unmuted")
        except Exception as e:
            self.speak(f"Error unmuting volume: {str(e)}")
    
    def minimize_all(self):
        """Minimize all windows / Show desktop"""
        try:
            system = platform.system()
            if system == "Windows":
                import pyautogui
                pyautogui.hotkey('win', 'd')
            elif system == "Darwin":
                subprocess.run(['osascript', '-e', 'tell application "Finder" to show desktop'])
            elif system == "Linux":
                subprocess.run(['xdotool', 'key', 'super+d'], capture_output=True)
            self.speak("Showing desktop")
        except Exception as e:
            self.speak(f"Error minimizing windows: {str(e)}")
    
    def lock_screen(self):
        """Lock the screen"""
        try:
            system = platform.system()
            if system == "Windows":
                subprocess.run(['rundll32.exe', 'user32.dll,LockWorkStation'])
            elif system == "Darwin":
                subprocess.run(['osascript', '-e', 'tell application "System Events" to keystroke "q" using {control down, command down}'])
            elif system == "Linux":
                subprocess.run(['gnome-screensaver-command', '-l'], capture_output=True)
            self.speak("Screen locked")
        except Exception as e:
            self.speak(f"Error locking screen: {str(e)}")
    
    def sleep_mode(self):
        """Put system to sleep"""
        self.speak("Putting system to sleep in 3 seconds")
        try:
            import time
            time.sleep(3)
            system = platform.system()
            if system == "Windows":
                subprocess.run(['rundll32.exe', 'powrprof.dll,SetSuspendState,0,1,0'])
            elif system == "Darwin":
                subprocess.run(['pmset', 'sleepnow'])
            elif system == "Linux":
                subprocess.run(['systemctl', 'suspend'])
        except Exception as e:
            self.speak(f"Error putting system to sleep: {str(e)}")
    
    def shutdown_system(self):
        """Shutdown the system"""
        self.speak("Shutting down system in 10 seconds. Say cancel to abort.")
        import time
        time.sleep(10)
        try:
            system = platform.system()
            if system == "Windows":
                subprocess.run(['shutdown', '/s', '/t', '0'])
            elif system == "Darwin":
                subprocess.run(['sudo', 'shutdown', '-h', 'now'])
            elif system == "Linux":
                subprocess.run(['sudo', 'shutdown', 'now'])
        except Exception as e:
            self.speak(f"Error shutting down: {str(e)}")
    
    def restart_system(self):
        """Restart the system"""
        self.speak("Restarting system in 10 seconds. Say cancel to abort.")
        import time
        time.sleep(10)
        try:
            system = platform.system()
            if system == "Windows":
                subprocess.run(['shutdown', '/r', '/t', '0'])
            elif system == "Darwin":
                subprocess.run(['sudo', 'shutdown', '-r', 'now'])
            elif system == "Linux":
                subprocess.run(['sudo', 'reboot'])
        except Exception as e:
            self.speak(f"Error restarting: {str(e)}")
    
    def tell_time(self):
        """Tell current time"""
        from datetime import datetime
        now = datetime.now()
        time_str = now.strftime("%I:%M %p")
        self.speak(f"The current time is {time_str}")
    
    def tell_date(self):
        """Tell current date"""
        from datetime import datetime
        now = datetime.now()
        date_str = now.strftime("%A, %B %d, %Y")
        self.speak(f"Today is {date_str}")
    
    def show_help(self):
        """Show available commands"""
        help_text = """
        Available voice commands:
        • Close all apps - Close all applications
        • Open [app name] - Open calculator, notepad, browser, etc.
        • Volume up/down - Adjust volume
        • Mute/Unmute - Toggle mute
        • Minimize all - Show desktop
        • Lock screen - Lock your computer
        • Sleep - Put system to sleep
        • Shut down - Shutdown computer
        • Restart - Restart computer
        • What time is it - Tell current time
        • What date is it - Tell current date
        • Help - Show this help message
        • Exit/Quit/Stop - Close the voice controller
        """
        print(help_text)
        self.speak("Here are the available commands. Check the console for details.")
    
    def exit_program(self):
        """Exit the program"""
        self.speak("Goodbye!")
        sys.exit(0)
    
    def process_command(self, command):
        """Process recognized command"""
        if not command:
            return
        
        # Check for exact matches first
        if command in self.commands:
            self.commands[command]()
            return
        
        # Check for partial matches
        for key, action in self.commands.items():
            if key in command:
                action()
                return
        
        self.speak(f"Sorry, I don't understand '{command}'. Say 'help' for available commands.")
    
    def run(self):
        """Main loop to listen and process commands"""
        self.speak("Voice controller started. How can I help you?")
        
        while True:
            command = self.listen()
            if command:
                self.process_command(command)


def check_dependencies():
    """Check and install required dependencies"""
    required_packages = ['SpeechRecognition', 'pyttsx3', 'pyautogui']
    
    print("Checking dependencies...")
    missing = []
    
    for package in required_packages:
        try:
            __import__(package.lower().replace('-', '_'))
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"Missing packages: {', '.join(missing)}")
        print("Installing missing packages...")
        import subprocess
        subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing)
        print("Dependencies installed successfully!")
    else:
        print("All dependencies are installed!")


if __name__ == "__main__":
    print("=" * 50)
    print("🎤 VOICE CONTROL SYSTEM")
    print("=" * 50)
    
    # Check and install dependencies
    check_dependencies()
    
    # Additional system-specific dependencies
    system = platform.system()
    if system == "Linux":
        try:
            subprocess.check_call(['which', 'xdotool'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            print("Note: Install xdotool for full functionality: sudo apt-get install xdotool")
    
    print("\nStarting Voice Controller...\n")
    
    try:
        controller = VoiceController()
        controller.run()
    except KeyboardInterrupt:
        print("\n\nProgram interrupted by user")
    except Exception as e:
        print(f"\nError: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure your microphone is connected and working")
        print("2. Grant microphone permissions to Python")
        print("3. Check your internet connection (required for speech recognition)")
        print("4. Run: pip install --upgrade SpeechRecognition pyttsx3 pyautogui")
