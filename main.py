from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
import requests

class JarvisMobile(App):
    def build(self):
        self.title = "JARVIS OS - Mobile Terminal"
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)

        self.status_label = Label(
            text="JARVIS: Online a připraven, pane.",
            size_hint_y=None, height=50,
            color=(0, 0.7, 1, 1)
        )
        layout.add_widget(self.status_label)

        self.scroll = ScrollView(size_hint=(1, 0.7))
        self.response_label = Label(
            text="Zde se objeví mé hlášení...",
            text_size=(None, None),
            halign='left', valign='top',
            size_hint=(1, None)
        )
        self.response_label.bind(texture_size=self.response_label.setter('size'))
        self.scroll.add_widget(self.response_label)
        layout.add_widget(self.scroll)

        self.input_field = TextInput(
            hint_text="Zadejte rozkaz nebo dotaz...",
            multiline=False,
            size_hint_y=None, height=100
        )
        layout.add_widget(self.input_field)

        send_btn = Button(
            text="ODESLAT",
            size_hint_y=None, height=80,
            background_color=(0, 0.5, 0.8, 1)
        )
        send_btn.bind(on_press=self.ask_jarvis)
        layout.add_widget(send_btn)

        return layout

    def ask_jarvis(self, instance):
        query = self.input_field.text
        if not query: return

        self.response_label.text = "Analyzuji data na centrále..."
        self.input_field.text = ""

        try:
            url = "http://100.122.254.86:8888/ask"
            payload = {"text": query}
            response = requests.post(url, json=payload, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                self.response_label.text = data.get("response", "Chyba v datech.")
            else:
                self.response_label.text = f"Centrála neodpovídá (Kód: {response.status_code})"
        except requests.exceptions.Timeout:
            self.response_label.text = "Spojení vypršelo. Jsem zřejmě příliš zabrán do hlubokých myšlenek, pane."
        except Exception as e:
            self.response_label.text = f"Spojení selhalo: Zkontrolujte Tailscale připojení.\nDetaily: {e}"

if __name__ == '__main__':
    JarvisMobile().run()
