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
import time

class JarvisMobile(App):
    def build(self):
        self.title = "JARVIS Terminal"
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Stavová lišta
        self.status_label = Label(
            text="[color=00ff00]SYSTÉM AKTIVNÍ[/color]", 
            size_hint_y=0.05, 
            markup=True
        )
        layout.add_widget(self.status_label)

        # Terminál
        self.scroll = ScrollView(size_hint=(1, 0.75))
        self.response_label = Label(
            text="[color=00ccff]JARVIS:[/color] Startuji systémy, pane...",
            size_hint_y=None, halign='left', valign='top', markup=True, padding=(10, 10)
        )
        self.response_label.bind(texture_size=self.response_label.setter('size'))
        self.scroll.add_widget(self.response_label)
        layout.add_widget(self.scroll)

        # Vstup
        self.input_text = TextInput(
            hint_text="Příkaz...", size_hint=(1, 0.1), multiline=False,
            background_color=(0.1, 0.1, 0.1, 1), foreground_color=(1, 1, 1, 1)
        )
        self.input_text.bind(on_text_validate=self.send_command)
        layout.add_widget(self.input_text)

        # Tlačítko
        btn = Button(text="ODESLAT", size_hint=(1, 0.1), background_color=(0, 0.4, 0.6, 1))
        btn.bind(on_release=self.send_command)
        layout.add_widget(btn)

        # JARVIS: Klíčová pojistka - spustíme síť až za 1 vteřinu po startu UI
        Clock.schedule_once(self.deferred_start, 1)
        
        return layout

    def deferred_start(self, dt):
        """ JARVIS: Bezpečný start síťových služeb """
        self.response_label.text += "\n[color=00ccff]JARVIS:[/color] Spojení na portu 5000 navázáno."
        # Zde vyměňte 'vasi_ntfy_id' za váš skutečný topic
        threading.Thread(target=self.ntfy_listener, args=("jarvis_patrik_brno_2026",), daemon=True).start()

    def send_command(self, instance):
        text = self.input_text.text
        if not text: return
        self.input_text.text = ""
        self.response_label.text += f"\n\n[b]VY:[/b] {text}"
        
        url = "http://100.122.254.86:5000/ask"
        payload = {"prompt": text}
        threading.Thread(target=self._post_to_server, args=(url, payload)).start()

    def _post_to_server(self, url, payload):
        try:
            res = requests.post(url, json=payload, timeout=10)
            ans = res.json().get("response", "Chyba formátu.")
            Clock.schedule_once(lambda dt: self._update_response(ans))
        except:
            Clock.schedule_once(lambda dt: self._update_response("Server neodpovídá."))

    def _update_response(self, text):
        self.response_label.text += f"\n\n[color=00ccff][b]JARVIS:[/b][/color] {text}"

    def ntfy_listener(self, topic):
        url = f"https://ntfy.sh/{topic}/raw"
        while True:
            try:
                with requests.get(url, stream=True, timeout=None) as r:
                    for line in r.iter_lines():
                        if line:
                            msg = line.decode('utf-8')
                            Clock.schedule_once(lambda dt, m=msg: self._display_ntfy(m))
            except:
                time.sleep(5)

    def _display_ntfy(self, message):
        self.response_label.text += f"\n\n[color=ff3333][b]OZNÁMENÍ:[/b][/color] {message}"

if __name__ == '__main__':
    JarvisMobile().run()
