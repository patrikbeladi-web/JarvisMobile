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
        # JARVIS: Hlavní kontejner na výšku
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Stavová lišta nahoře
        self.status_label = Label(
            text="[color=00ff00]SYSTÉM NOMINÁLNÍ[/color]", 
            size_hint_y=0.05, 
            markup=True
        )
        layout.add_widget(self.status_label)

        # Terminálové okno (scrollable)
        self.scroll = ScrollView(size_hint=(1, 0.75))
        self.response_label = Label(
            text="[color=00ccff]JARVIS:[/color] Vítejte zpět, pane. Čekám na vaše rozkazy na portu 5000.",
            size_hint_y=None, 
            halign='left', 
            valign='top', 
            markup=True,
            padding=(10, 10)
        )
        self.response_label.bind(texture_size=self.response_label.setter('size'))
        self.scroll.add_widget(self.response_label)
        layout.add_widget(self.scroll)

        # Vstupní pole
        self.input_text = TextInput(
            hint_text="Zadejte příkaz...", 
            size_hint=(1, 0.1), 
            multiline=False,
            background_color=(0.1, 0.1, 0.1, 1),
            foreground_color=(1, 1, 1, 1),
            cursor_color=(0, 0.8, 1, 1)
        )
        self.input_text.bind(on_text_validate=self.send_command)
        layout.add_widget(self.input_text)

        # Tlačítko Odeslat
        btn = Button(
            text="ODESLAT", 
            size_hint=(1, 0.1), 
            background_color=(0, 0.4, 0.6, 1),
            font_weight='bold'
        )
        btn.bind(on_release=self.send_command)
        layout.add_widget(btn)

        # JARVIS: Aktivace NTFY přijímače na pozadí
        # Změňte 'vasi_ntfy_id' na váš skutečný ntfy topic
        threading.Thread(target=self.ntfy_listener, args=("vasi_ntfy_id",), daemon=True).start()

        return layout

    def send_command(self, instance):
        text = self.input_text.text
        if not text: return
        self.input_text.text = ""
        
        # Výpis uživatelova textu
        self.response_label.text += f"\n\n[b]VY:[/b] {text}"
        
        # Spojení na váš server (Tailscale IP a port 5000)
        url = "http://100.122.254.86:5000/ask"
        payload = {"prompt": text}
        
        # Spuštění požadavku v samostatném vlákně, aby UI nezamrzlo
        threading.Thread(target=self._post_to_server, args=(url, payload)).start()

    def _post_to_server(self, url, payload):
        try:
            res = requests.post(url, json=payload, timeout=10)
            if res.status_code == 200:
                ans = res.json().get("response", "Systém neodpovídá standardně.")
                # Bezpečný update UI z jiného vlákna
                Clock.schedule_once(lambda dt: self._update_response(ans))
            else:
                Clock.schedule_once(lambda dt: self._update_response(f"Chyba serveru: {res.status_code}"))
        except Exception as e:
            Clock.schedule_once(lambda dt: self._update_response("Spojení selhalo. Ověřte Tailscale."))

    def _update_response(self, text):
        self.response_label.text += f"\n\n[color=00ccff][b]JARVIS:[/b][/color] {text}"

    def ntfy_listener(self, topic):
        """ JARVIS: Neustále naslouchá na ntfy.sh a předává zprávy do chatu. """
        url = f"https://ntfy.sh/{topic}/raw"
        while True:
            try:
                with requests.get(url, stream=True, timeout=None) as r:
                    for line in r.iter_lines():
                        if line:
                            msg = line.decode('utf-8')
                            Clock.schedule_once(lambda dt, m=msg: self._display_ntfy(m))
            except:
                time.sleep(5) # Při výpadku sítě počkáme a zkusíme znovu

    def _display_ntfy(self, message):
        self.response_label.text += f"\n\n[color=ff3333][b]OZNÁMENÍ:[/b][/color] {message}"

if __name__ == '__main__':
    JarvisMobile().run()
