import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
import requests
import threading
from plyer import stt, tts

class JarvisMobile(App):
    def build(self):
        self.title = "JARVIS Terminal v1.4"
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        # Horní status bar
        self.status_label = Label(
            text="[b][color=00ff00]SYSTÉM AKTIVNÍ[/color][/b]", 
            size_hint_y=0.05, markup=True
        )
        layout.add_widget(self.status_label)

        # Hlavní okno s automatickým zalamováním textu
        self.scroll = ScrollView(size_hint=(1, 0.7))
        self.response_label = Label(
            text="[color=00ccff]JARVIS:[/color] Čekám na vaše rozkazy, pane. Nyní i hlasem.",
            size_hint_y=None,
            halign='left',
            valign='top',
            markup=True,
            # KLÍČOVÁ OPRAVA: Text se zalomí podle šířky obrazovky
            text_size=(kivy.core.window.Window.width - 40, None)
        )
        self.response_label.bind(texture_size=self.response_label.setter('size'))
        self.scroll.add_widget(self.response_label)
        layout.add_widget(self.scroll)

        # Tlačítko pro MLUVENÍ
        self.mic_btn = Button(
            text="[b]POVEDZTE ROZKAZ[/b]",
            size_hint=(1, 0.15),
            background_color=(0, 0.6, 1, 1),
            markup=True
        )
        self.mic_btn.bind(on_release=self.start_listening)
        layout.add_widget(self.mic_btn)

        # Záložní textové pole
        self.input_text = TextInput(
            hint_text="Nebo pište zde...", size_hint=(1, 0.1), multiline=False,
            background_color=(0.1, 0.1, 0.1, 1), foreground_color=(1, 1, 1, 1)
        )
        self.input_text.bind(on_text_validate=self.send_text)
        layout.add_widget(self.input_text)

        return layout

    def start_listening(self, instance):
        """ JARVIS: Zapne mikrofon Androidu """
        try:
            self.response_label.text += "\n\n[b]SYSTÉM:[/b] Naslouchám..."
            stt.start()
            # Počkáme na výsledek (v reálné aplikaci by to chtělo callback)
            Clock.schedule_once(self.check_voice_results, 3)
        except Exception as e:
            self.response_label.text += f"\n[b]CHYBA:[/b] Mikrofon selhal: {e}"

    def check_voice_results(self, dt):
        if stt.results:
            voice_text = stt.results[0]
            self.send_to_server(voice_text)

    def send_text(self, instance):
        text = self.input_text.text
        if text:
            self.input_text.text = ""
            self.send_to_server(text)

    def send_to_server(self, text):
        self.response_label.text += f"\n\n[b]VY:[/b] {text}"
        url = "http://100.122.254.86:5000/ask"
        payload = {"prompt": text}
        threading.Thread(target=self._async_request, args=(url, payload)).start()

    def _async_request(self, url, payload):
        try:
            res = requests.post(url, json=payload, timeout=10)
            ans = res.json().get("response", "Chyba odpovědi.")
            Clock.schedule_once(lambda dt: self._process_response(ans))
        except:
            Clock.schedule_once(lambda dt: self._process_response("Server je offline."))

    def _process_response(self, text):
        self.response_label.text += f"\n\n[color=00ccff][b]JARVIS:[/b][/color] {text}"
        # JARVIS: Teď budu i mluvit!
        try:
            tts.speak(text)
        except:
            pass

if __name__ == '__main__':
    JarvisMobile().run()
