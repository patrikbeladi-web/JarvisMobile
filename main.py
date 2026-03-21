import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
import requests

class JarvisMobile(App):
    def build(self):
        self.title = "JARVIS Terminal"
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)

        # Displej pro výstup (přidáno markup pro barvy)
        self.scroll = ScrollView(size_hint=(1, 0.8))
        self.response_label = Label(
            text="[color=00ccff]JARVIS:[/color] Systémy online, pane. Port 5000 připraven.",
            size_hint_y=None, halign='left', valign='top', markup=True
        )
        self.response_label.bind(texture_size=self.response_label.setter('size'))
        self.scroll.add_widget(self.response_label)
        layout.add_widget(self.scroll)

        # Pole pro vstup
        self.input_text = TextInput(hint_text="Zadejte rozkaz...", size_hint=(1, 0.1), multiline=False)
        self.input_text.bind(on_text_validate=self.send_command)
        layout.add_widget(self.input_text)

        # Tlačítko Odeslat
        btn = Button(text="ODESLAT", size_hint=(1, 0.1), background_color=(0, 0.6, 0.8, 1))
        btn.bind(on_release=self.send_command)
        layout.add_widget(btn)

        return layout

    def send_command(self, instance):
        text = self.input_text.text
        if not text: return
        self.input_text.text = ""
        self.response_label.text += f"\n\n[b]VY:[/b] {text}"
        
        # JARVIS: Spojení na váš dashboard port 5000
        url = "http://100.122.254.86:5000/ask"
        payload = {"prompt": text}
        
        try:
            res = requests.post(url, json=payload, timeout=10)
            ans = res.json().get("response", "Nerozumím odpovědi ze serveru.")
            self.response_label.text += f"\n\n[color=00ccff][b]JARVIS:[/b][/color] {ans}"
        except Exception as e:
            self.response_label.text += f"\n\n[b]CHYBA:[/b] Spojení selhalo. Ověřte Tailscale a Docker."

if __name__ == '__main__':
    JarvisMobile().run()
