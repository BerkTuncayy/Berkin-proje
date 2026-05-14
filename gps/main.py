from kivy.lang import Builder
from kivymd.app import MDApp
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton
from PIL import Image, ImageDraw
import requests

KV = """
MDBoxLayout:
    orientation: "vertical"

    MDToolbar:
        title: "📍 Cumhuriyet Mahallesi GPS"
        md_bg_color: app.theme_cls.primary_color
        specific_text_color: 1,1,1,1

    Image:
        id: map_img
        source: "haritam.png"

    MDCard:
        orientation: "vertical"
        padding: "10dp"
        size_hint_y: 0.25
        md_bg_color: 1,1,1,1
        elevation: 4
        radius: [15]

        MDLabel:
            id: coord_label
            text: "Konum bekleniyor..."
            halign: "center"
            theme_text_color: "Primary"

        MDBoxLayout:
            orientation: "horizontal"
            spacing: "10dp"
            pos_hint: {"center_x": 0.5}

            MDIconButton:
                icon: "crosshairs-gps"
                user_font_size: "32sp"
                on_release: app.refresh_location()

            MDRaisedButton:
                text: "Konumu Yenile"
                on_release: app.refresh_location()

            MDIconButton:
                icon: "refresh"
                user_font_size: "32sp"
                on_release: app.refresh_location()
"""

class GPSApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        return Builder.load_string(KV)

    def refresh_location(self):
        try:
            resp = requests.get("https://ipinfo.io/json")
            data = resp.json()
            lat, lon = map(float, data["loc"].split(","))
            print(f"[DEBUG] IP’den gelen koordinatlar: {lat}, {lon}")
            self.on_location(lat=lat, lon=lon)
        except Exception as e:
            print(f"[DEBUG] Konum alınamadı: {e}")
            self.root.ids.coord_label.text = "Konum alınamadı, sahte Cumhuriyet Mahallesi koordinatı..."
            self.on_location(lat=39.97, lon=32.82)

    def on_location(self, **kwargs):
        lat = kwargs.get('lat')
        lon = kwargs.get('lon')
        print(f"[DEBUG] Kullanılan koordinatlar: Lat={lat}, Lon={lon}")
        self.root.ids.coord_label.text = f"Lat: {lat}, Lon: {lon}"

        img = Image.open("haritam.png")
        width, height = img.size

        # Cumhuriyet Mahallesi sınırları
        min_lon, max_lon = 32.75, 32.90
        min_lat, max_lat = 39.95, 40.00

        # Koordinat → piksel dönüşümü
        x = int((lon - min_lon) / (max_lon - min_lon) * width)
        y = int((max_lat - lat) / (max_lat - min_lat) * height)
        print(f"[DEBUG] Piksel konumu: x={x}, y={y}")

        # Nokta çiz (daha büyük ve belirgin)
        draw = ImageDraw.Draw(img)
        r = 20
        draw.ellipse((x-r, y-r, x+r, y+r), fill="red")

        img.save("haritam_konumlu.png")

        # Görseli cache’den temizleyip yeniden yükle
        self.root.ids.map_img.source = ""
        self.root.ids.map_img.source = "haritam_konumlu.png"
        self.root.ids.map_img.reload()

if __name__ == "__main__":
    GPSApp().run()
