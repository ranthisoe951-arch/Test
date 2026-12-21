import json
import os
from datetime import datetime

from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.metrics import dp, sp
from kivy.properties import BooleanProperty, NumericProperty, StringProperty
from kivy.uix.screenmanager import ScreenManager
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivymd.uix.screen import MDScreen

FONT_FILE = "Pyidaungsu.ttf"
STATE_FILE = "verb_dict_state.json"
JSON_PATH = "english_verbs_20000_v1-v4_myanmar_complete.json"

KV = """
#:import hex kivy.utils.get_color_from_hex

<BaseScreenBg@MDBoxLayout>:
    orientation: 'vertical'
    padding: [dp(14), dp(12)]
    spacing: dp(10)
    canvas.before:
        Color:
            rgba: hex('#070A1A') if app.theme_cls.theme_style == 'Dark' else hex('#F1F5F9')
        Rectangle:
            pos: self.pos
            size: self.size

<PanelCard@MDCard>:
    orientation: 'vertical'
    size_hint_y: None
    radius: [18, 18, 18, 18]
    line_width: 1.1
    md_bg_color: hex('#0E1733') if app.theme_cls.theme_style == 'Dark' else hex('#FFFFFF')
    line_color: hex('#1E3A5F') if app.theme_cls.theme_style == 'Dark' else hex('#CBD5E1')

<TileCard@MDCard>:
    orientation: 'vertical'
    padding: dp(10)
    spacing: dp(4)
    radius: [20, 20, 20, 20]
    ripple_behavior: True

<VerbResultCard>:
    orientation: 'vertical'
    size_hint_y: None
    height: dp(116)
    padding: [dp(14), dp(10)]
    spacing: dp(2)
    radius: [16, 16, 16, 16]
    ripple_behavior: True
    md_bg_color: hex('#0E1B38') if app.theme_cls.theme_style == 'Dark' else hex('#FFFFFF')
    line_color: hex('#00E5FF') if root.is_selected else (hex('#233863') if app.theme_cls.theme_style == 'Dark' else hex('#CBD5E1'))
    line_width: 1.5 if root.is_selected else 1.0
    on_release: app.open_verb_details(root.get_payload())

    MDBoxLayout:
        size_hint_y: None
        height: dp(30)
        MDLabel:
            text: root.v1_display
            font_name: app.font_name
            font_size: sp(19)
            bold: True
            valign: 'middle'
            shorten: True
            shorten_from: 'right'
            theme_text_color: 'Custom'
            text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
        MDIconButton:
            icon: 'volume-high'
            size_hint: None, None
            size: dp(36), dp(36)
            pos_hint: {'center_y': 0.5}
            on_release: app.speak_word(root.v1)

    MDLabel:
        text: root.forms_compact
        font_name: app.font_name
        font_size: sp(12.5)
        size_hint_y: None
        height: dp(20)
        valign: 'middle'
        shorten: True
        shorten_from: 'right'
        theme_text_color: 'Custom'
        text_color: hex('#CBD5E1') if app.theme_cls.theme_style == 'Dark' else hex('#475569')

    MDLabel:
        text: root.meaning_short
        font_name: app.font_name
        text_language: 'my'
        font_size: sp(15)
        size_hint_y: None
        height: dp(36)
        valign: 'middle'
        shorten: True
        shorten_from: 'right'
        theme_text_color: 'Custom'
        text_color: hex('#7DD3FC') if app.theme_cls.theme_style == 'Dark' else hex('#0369A1')

<SimpleWordRow>:
    orientation: 'horizontal'
    size_hint_y: None
    height: dp(76)
    padding: [dp(12), dp(8)]
    spacing: dp(10)
    radius: [16, 16, 16, 16]
    ripple_behavior: True
    md_bg_color: hex('#0E1B38') if app.theme_cls.theme_style == 'Dark' else hex('#FFFFFF')
    line_color: hex('#233863') if app.theme_cls.theme_style == 'Dark' else hex('#CBD5E1')
    line_width: 1.0
    on_release: app.open_verb_details(root.get_payload())

    MDIcon:
        icon: root.leading_icon
        size_hint: None, None
        size: dp(28), dp(28)
        pos_hint: {'center_y': 0.5}
        theme_text_color: 'Custom'
        text_color: hex('#FACC15') if root.leading_icon == 'star' else hex('#60A5FA')

    MDBoxLayout:
        orientation: 'vertical'
        pos_hint: {'center_y': 0.5}
        size_hint_y: None
        height: dp(52)
        MDLabel:
            text: root.v1
            font_name: app.font_name
            font_size: sp(17.5)
            bold: True
            valign: 'middle'
            shorten: True
            shorten_from: 'right'
            theme_text_color: 'Custom'
            text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
        MDLabel:
            text: root.meaning_short
            font_name: app.font_name
            text_language: 'my'
            font_size: sp(13.5)
            valign: 'middle'
            shorten: True
            shorten_from: 'right'
            theme_text_color: 'Custom'
            text_color: hex('#94A3B8') if app.theme_cls.theme_style == 'Dark' else hex('#475569')

    MDLabel:
        text: root.date_text
        font_size: sp(12)
        size_hint: None, None
        size: dp(56), dp(24)
        pos_hint: {'center_y': 0.5}
        halign: 'right'
        valign: 'middle'
        theme_text_color: 'Custom'
        text_color: hex('#94A3B8') if app.theme_cls.theme_style == 'Dark' else hex('#64748B')

    MDIconButton:
        icon: 'volume-high'
        size_hint: None, None
        size: dp(36), dp(36)
        pos_hint: {'center_y': 0.5}
        on_release: app.speak_word(root.v1)

# HOME
<HomeScreen>:
    name: 'home'
    BaseScreenBg:
        padding: [dp(18), dp(14), dp(18), dp(16)]
        spacing: dp(14)

        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            MDIconButton:
                icon: 'menu'
                pos_hint: {'center_y': 0.5}
                on_release: app.open_quick_info()
            MDBoxLayout:
            MDIconButton:
                icon: 'weather-night' if app.theme_cls.theme_style == 'Dark' else 'white-balance-sunny'
                pos_hint: {'center_y': 0.5}
                on_release: app.toggle_dark_light()

        MDBoxLayout:
            orientation: 'vertical'
            size_hint_y: None
            height: dp(156)
            spacing: dp(4)
            MDIcon:
                icon: 'book-open-page-variant'
                font_size: sp(64)
                size_hint_y: None
                height: dp(74)
                halign: 'center'
                theme_text_color: 'Custom'
                text_color: hex('#38BDF8')
            MDLabel:
                text: "[b]English Verb[/b] [color=#22D3EE]Dictionary[/color]"
                markup: True
                halign: 'center'
                font_size: sp(28)
                size_hint_y: None
                height: dp(42)
                theme_text_color: 'Custom'
                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
            MDLabel:
                id: home_subtitle
                text: "Verb 1 to 4  •  English - Myanmar"
                halign: 'center'
                font_size: sp(13)
                size_hint_y: None
                height: dp(24)
                theme_text_color: 'Custom'
                text_color: hex('#CBD5E1') if app.theme_cls.theme_style == 'Dark' else hex('#475569')

        MDCard:
            size_hint_y: None
            height: dp(54)
            radius: [27, 27, 27, 27]
            padding: [dp(14), 0, dp(6), 0]
            line_width: 1.4
            line_color: hex('#00E5FF')
            md_bg_color: hex('#0B1633') if app.theme_cls.theme_style == 'Dark' else hex('#FFFFFF')
            MDIcon:
                icon: 'magnify'
                size_hint: None, None
                size: dp(26), dp(26)
                pos_hint: {'center_y': 0.5}
                theme_text_color: 'Custom'
                text_color: hex('#94A3B8')
            TextInput:
                id: home_search
                hint_text: "Search verb..."
                font_name: app.font_name
                text_language: 'my'
                font_size: sp(16)
                multiline: False
                background_normal: ''
                background_active: ''
                background_color: 0, 0, 0, 0
                foreground_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                hint_text_color: hex('#94A3B8')
                padding: [dp(6), dp(15)]
                pos_hint: {'center_y': 0.5}
                on_text_validate: app.go_to_search(self.text)
            MDIconButton:
                icon: 'arrow-right-circle'
                pos_hint: {'center_y': 0.5}
                on_release: app.go_to_search(home_search.text)

        MDGridLayout:
            cols: 2
            spacing: dp(14)
            size_hint_y: None
            height: dp(232)

            TileCard:
                md_bg_color: hex('#0284C7')
                on_release: app.go_to_search("")
                MDBoxLayout:
                MDIcon:
                    icon: 'book-alphabet'
                    font_size: sp(38)
                    size_hint_y: None
                    height: dp(44)
                    halign: 'center'
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDLabel:
                    text: "Verb List"
                    bold: True
                    halign: 'center'
                    font_size: sp(17)
                    size_hint_y: None
                    height: dp(26)
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDLabel:
                    text: "(A - Z)"
                    halign: 'center'
                    font_size: sp(12)
                    size_hint_y: None
                    height: dp(18)
                    theme_text_color: 'Custom'
                    text_color: hex('#E0F2FE')
                MDBoxLayout:

            TileCard:
                md_bg_color: hex('#A16207')
                on_release: app.switch_screen('favorites')
                MDBoxLayout:
                MDIcon:
                    icon: 'star'
                    font_size: sp(40)
                    size_hint_y: None
                    height: dp(46)
                    halign: 'center'
                    theme_text_color: 'Custom'
                    text_color: hex('#FDE047')
                MDLabel:
                    text: "Favorites"
                    bold: True
                    halign: 'center'
                    font_size: sp(17)
                    size_hint_y: None
                    height: dp(28)
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDBoxLayout:

            TileCard:
                md_bg_color: hex('#6D28D9')
                on_release: app.switch_screen('history')
                MDBoxLayout:
                MDIcon:
                    icon: 'history'
                    font_size: sp(40)
                    size_hint_y: None
                    height: dp(46)
                    halign: 'center'
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDLabel:
                    text: "History"
                    bold: True
                    halign: 'center'
                    font_size: sp(17)
                    size_hint_y: None
                    height: dp(28)
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDBoxLayout:

            TileCard:
                md_bg_color: hex('#1D4ED8')
                on_release: app.switch_screen('settings')
                MDBoxLayout:
                MDIcon:
                    icon: 'cog'
                    font_size: sp(40)
                    size_hint_y: None
                    height: dp(46)
                    halign: 'center'
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDLabel:
                    text: "Settings"
                    bold: True
                    halign: 'center'
                    font_size: sp(17)
                    size_hint_y: None
                    height: dp(28)
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDBoxLayout:

        MDLabel:
            text: "[i]Learn English\\nEasily & Smartly[/i]"
            markup: True
            halign: 'center'
            font_size: sp(18)
            theme_text_color: 'Custom'
            text_color: hex('#E2E8F0') if app.theme_cls.theme_style == 'Dark' else hex('#334155')

# SEARCH
<SearchScreen>:
    name: 'search'
    BaseScreenBg:
        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            MDIconButton:
                icon: 'arrow-left'
                pos_hint: {'center_y': 0.5}
                on_release: app.switch_screen('home')
            MDLabel:
                text: "Search Results"
                font_size: sp(20)
                bold: True
                valign: 'middle'
                theme_text_color: 'Custom'
                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
            MDLabel:
                id: result_count_lbl
                text: ""
                font_size: sp(12.5)
                halign: 'right'
                valign: 'middle'
                size_hint_x: None
                width: dp(100)
                theme_text_color: 'Custom'
                text_color: hex('#38BDF8')

        MDCard:
            size_hint_y: None
            height: dp(50)
            radius: [25, 25, 25, 25]
            padding: [dp(12), 0, dp(6), 0]
            line_width: 1.1
            line_color: hex('#334155')
            md_bg_color: hex('#0E1936') if app.theme_cls.theme_style == 'Dark' else hex('#FFFFFF')
            MDIcon:
                icon: 'magnify'
                size_hint: None, None
                size: dp(26), dp(26)
                pos_hint: {'center_y': 0.5}
                theme_text_color: 'Custom'
                text_color: hex('#94A3B8')
            TextInput:
                id: search_box
                hint_text: "Type the word..."
                font_name: app.font_name
                text_language: 'my'
                font_size: sp(16)
                multiline: False
                background_normal: ''
                background_active: ''
                background_color: 0, 0, 0, 0
                foreground_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                hint_text_color: hex('#94A3B8')
                padding: [dp(6), dp(13)]
                pos_hint: {'center_y': 0.5}
                on_text: app.on_search_text(self.text)
            MDIconButton:
                icon: 'close'
                pos_hint: {'center_y': 0.5}
                on_release: search_box.text = ""

        RecycleView:
            id: rv_search
            viewclass: 'VerbResultCard'
            size_hint_y: 1
            scroll_type: ['bars', 'content']
            bar_width: dp(5)
            RecycleBoxLayout:
                default_size: None, dp(116)
                default_size_hint: 1, None
                size_hint_y: None
                height: self.minimum_height
                orientation: 'vertical'
                spacing: dp(10)

# DETAILS
<DetailsScreen>:
    name: 'details'
    BaseScreenBg:
        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            MDIconButton:
                icon: 'arrow-left'
                pos_hint: {'center_y': 0.5}
                on_release: app.go_back_from_details()
            MDLabel:
                text: "Verb Details"
                font_size: sp(20)
                bold: True
                valign: 'middle'
                theme_text_color: 'Custom'
                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
            MDIconButton:
                icon: 'star' if app.current_is_fav else 'star-outline'
                pos_hint: {'center_y': 0.5}
                theme_icon_color: 'Custom'
                icon_color: hex('#FACC15') if app.current_is_fav else hex('#94A3B8')
                on_release: app.toggle_favorite_current()

        ScrollView:
            size_hint_y: 1
            do_scroll_x: False
            MDBoxLayout:
                orientation: 'vertical'
                size_hint_y: None
                height: self.minimum_height
                spacing: dp(12)

                MDCard:
                    size_hint_y: None
                    height: dp(124)
                    radius: [20, 20, 20, 20]
                    padding: [dp(18), dp(14)]
                    md_bg_color: hex('#1D4ED8')
                    MDBoxLayout:
                        orientation: 'vertical'
                        spacing: dp(4)
                        MDLabel:
                            text: app.current_v1_display
                            font_name: app.font_name
                            font_size: sp(28)
                            bold: True
                            theme_text_color: 'Custom'
                            text_color: 1, 1, 1, 1
                        MDLabel:
                            text: "/verb/"
                            font_size: sp(13.5)
                            theme_text_color: 'Custom'
                            text_color: hex('#DBEAFE')
                    MDIconButton:
                        icon: 'volume-high'
                        icon_size: sp(28)
                        pos_hint: {'center_y': 0.5}
                        theme_icon_color: 'Custom'
                        icon_color: 1, 1, 1, 1
                        on_release: app.speak_word(app.current_v1)

                PanelCard:
                    height: dp(172)
                    padding: [dp(14), dp(12)]
                    spacing: dp(8)
                    MDLabel:
                        text: "Verb Forms"
                        bold: True
                        font_size: sp(15)
                        size_hint_y: None
                        height: dp(24)
                        theme_text_color: 'Custom'
                        text_color: hex('#93C5FD') if app.theme_cls.theme_style == 'Dark' else hex('#1D4ED8')
                    MDGridLayout:
                        cols: 2
                        spacing: dp(8)
                        MDCard:
                            radius: [12, 12, 12, 12]
                            padding: dp(8)
                            md_bg_color: hex('#16254D') if app.theme_cls.theme_style == 'Dark' else hex('#EFF6FF')
                            MDLabel:
                                text: "V1: " + app.current_v1
                                font_name: app.font_name
                                halign: 'center'
                                valign: 'middle'
                                theme_text_color: 'Custom'
                                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                        MDCard:
                            radius: [12, 12, 12, 12]
                            padding: dp(8)
                            md_bg_color: hex('#16254D') if app.theme_cls.theme_style == 'Dark' else hex('#EFF6FF')
                            MDLabel:
                                text: "V2: " + app.current_v2
                                font_name: app.font_name
                                halign: 'center'
                                valign: 'middle'
                                theme_text_color: 'Custom'
                                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                        MDCard:
                            radius: [12, 12, 12, 12]
                            padding: dp(8)
                            md_bg_color: hex('#16254D') if app.theme_cls.theme_style == 'Dark' else hex('#EFF6FF')
                            MDLabel:
                                text: "V3: " + app.current_v3
                                font_name: app.font_name
                                halign: 'center'
                                valign: 'middle'
                                theme_text_color: 'Custom'
                                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                        MDCard:
                            radius: [12, 12, 12, 12]
                            padding: dp(8)
                            md_bg_color: hex('#16254D') if app.theme_cls.theme_style == 'Dark' else hex('#EFF6FF')
                            MDLabel:
                                text: "V4: " + app.current_v4
                                font_name: app.font_name
                                halign: 'center'
                                valign: 'middle'
                                theme_text_color: 'Custom'
                                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')

                PanelCard:
                    height: self.minimum_height
                    padding: dp(16)
                    spacing: dp(6)
                    MDLabel:
                        text: "Myanmar Meaning"
                        bold: True
                        font_size: sp(15)
                        size_hint_y: None
                        height: dp(24)
                        theme_text_color: 'Custom'
                        text_color: hex('#93C5FD') if app.theme_cls.theme_style == 'Dark' else hex('#1D4ED8')
                    MDLabel:
                        text: app.current_meaning
                        font_name: app.font_name
                        text_language: 'my'
                        font_size: sp(18)
                        size_hint_y: None
                        height: self.texture_size[1] + dp(6)
                        text_size: self.width, None
                        theme_text_color: 'Custom'
                        text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')

                PanelCard:
                    height: dp(92) if app.show_example_sentence else 0
                    opacity: 1 if app.show_example_sentence else 0
                    disabled: not app.show_example_sentence
                    padding: dp(16)
                    spacing: dp(4)
                    MDLabel:
                        text: "Example Sentence"
                        bold: True
                        font_size: sp(15)
                        size_hint_y: None
                        height: dp(24)
                        theme_text_color: 'Custom'
                        text_color: hex('#FDE047') if app.theme_cls.theme_style == 'Dark' else hex('#A16207')
                    MDLabel:
                        text: "I " + app.current_v1 + " every day."
                        font_size: sp(15)
                        theme_text_color: 'Custom'
                        text_color: hex('#E2E8F0') if app.theme_cls.theme_style == 'Dark' else hex('#1E293B')

        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            spacing: dp(12)
            MDRaisedButton:
                text: "Remove Favorite" if app.current_is_fav else "Add to Favorites"
                md_bg_color: hex('#4C1D95')
                size_hint_x: 0.5
                on_release: app.toggle_favorite_current()
            MDRaisedButton:
                text: "Share"
                md_bg_color: hex('#3730A3')
                size_hint_x: 0.5
                on_release: app.share_current_verb()

# FAVORITES
<FavoritesScreen>:
    name: 'favorites'
    BaseScreenBg:
        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            MDIconButton:
                icon: 'arrow-left'
                pos_hint: {'center_y': 0.5}
                on_release: app.switch_screen('home')
            MDLabel:
                text: "Favorites"
                font_size: sp(20)
                bold: True
                valign: 'middle'
                theme_text_color: 'Custom'
                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
            MDIconButton:
                icon: 'trash-can-outline'
                pos_hint: {'center_y': 0.5}
                on_release: app.clear_favorites()
        RecycleView:
            id: rv_fav
            viewclass: 'SimpleWordRow'
            size_hint_y: 1
            RecycleBoxLayout:
                default_size: None, dp(76)
                default_size_hint: 1, None
                size_hint_y: None
                height: self.minimum_height
                orientation: 'vertical'
                spacing: dp(10)
        MDRaisedButton:
            text: "Clear All"
            md_bg_color: hex('#312E81')
            size_hint_x: 1
            on_release: app.clear_favorites()

# HISTORY
<HistoryScreen>:
    name: 'history'
    BaseScreenBg:
        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            MDIconButton:
                icon: 'arrow-left'
                pos_hint: {'center_y': 0.5}
                on_release: app.switch_screen('home')
            MDLabel:
                text: "History"
                font_size: sp(20)
                bold: True
                valign: 'middle'
                theme_text_color: 'Custom'
                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
            MDIconButton:
                icon: 'trash-can-outline'
                pos_hint: {'center_y': 0.5}
                on_release: app.clear_history()
        RecycleView:
            id: rv_hist
            viewclass: 'SimpleWordRow'
            size_hint_y: 1
            RecycleBoxLayout:
                default_size: None, dp(76)
                default_size_hint: 1, None
                size_hint_y: None
                height: self.minimum_height
                orientation: 'vertical'
                spacing: dp(10)
        MDRaisedButton:
            text: "Clear History"
            md_bg_color: hex('#312E81')
            size_hint_x: 1
            on_release: app.clear_history()

# SETTINGS
<SettingsScreen>:
    name: 'settings'
    BaseScreenBg:
        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            MDIconButton:
                icon: 'arrow-left'
                pos_hint: {'center_y': 0.5}
                on_release: app.switch_screen('home')
            MDLabel:
                text: "Settings"
                font_size: sp(20)
                bold: True
                valign: 'middle'
                theme_text_color: 'Custom'
                text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')

        PanelCard:
            height: dp(136)
            padding: dp(14)
            spacing: dp(10)
            MDLabel:
                text: "Appearance"
                bold: True
                font_size: sp(15)
                size_hint_y: None
                height: dp(22)
                theme_text_color: 'Custom'
                text_color: hex('#E2E8F0') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
            MDBoxLayout:
                spacing: dp(10)
                TileCard:
                    md_bg_color: hex('#6D28D9') if app.appearance_mode == 'light' else hex('#1E293B')
                    on_release: app.set_appearance_mode('light')
                    MDBoxLayout:
                    MDIcon:
                        icon: 'white-balance-sunny'
                        halign: 'center'
                        theme_text_color: 'Custom'
                        text_color: hex('#FACC15')
                    MDLabel:
                        text: "Light"
                        halign: 'center'
                        theme_text_color: 'Custom'
                        text_color: 1, 1, 1, 1
                    MDBoxLayout:
                TileCard:
                    md_bg_color: hex('#6D28D9') if app.appearance_mode == 'dark' else hex('#1E293B')
                    on_release: app.set_appearance_mode('dark')
                    MDBoxLayout:
                    MDIcon:
                        icon: 'weather-night'
                        halign: 'center'
                        theme_text_color: 'Custom'
                        text_color: 1, 1, 1, 1
                    MDLabel:
                        text: "Dark"
                        halign: 'center'
                        theme_text_color: 'Custom'
                        text_color: 1, 1, 1, 1
                    MDBoxLayout:
                TileCard:
                    md_bg_color: hex('#6D28D9') if app.appearance_mode == 'auto' else hex('#1E293B')
                    on_release: app.set_appearance_mode('auto')
                    MDBoxLayout:
                    MDIcon:
                        icon: 'theme-light-dark'
                        halign: 'center'
                        theme_text_color: 'Custom'
                        text_color: 1, 1, 1, 1
                    MDLabel:
                        text: "Auto"
                        halign: 'center'
                        theme_text_color: 'Custom'
                        text_color: 1, 1, 1, 1
                    MDBoxLayout:

        PanelCard:
            height: dp(176)
            padding: [dp(14), dp(8)]
            spacing: dp(4)

            MDBoxLayout:
                size_hint_y: None
                height: dp(52)
                spacing: dp(10)
                MDIcon:
                    icon: 'volume-high'
                    size_hint: None, None
                    size: dp(28), dp(28)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#38BDF8')
                MDLabel:
                    text: "Enable Sound"
                    valign: 'middle'
                    theme_text_color: 'Custom'
                    text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                MDSwitch:
                    active: app.enable_sound
                    pos_hint: {'center_y': 0.5}
                    on_active: app.set_setting('enable_sound', self.active)

            MDBoxLayout:
                size_hint_y: None
                height: dp(52)
                spacing: dp(10)
                MDIcon:
                    icon: 'file-document-outline'
                    size_hint: None, None
                    size: dp(28), dp(28)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#38BDF8')
                MDLabel:
                    text: "Show Example Sentence"
                    valign: 'middle'
                    theme_text_color: 'Custom'
                    text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                MDSwitch:
                    active: app.show_example_sentence
                    pos_hint: {'center_y': 0.5}
                    on_active: app.set_setting('show_example_sentence', self.active)

            MDBoxLayout:
                size_hint_y: None
                height: dp(52)
                spacing: dp(10)
                MDIcon:
                    icon: 'history'
                    size_hint: None, None
                    size: dp(28), dp(28)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#38BDF8')
                MDLabel:
                    text: "Keep History"
                    valign: 'middle'
                    theme_text_color: 'Custom'
                    text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                MDSwitch:
                    active: app.keep_history
                    pos_hint: {'center_y': 0.5}
                    on_active: app.set_setting('keep_history', self.active)

        PanelCard:
            height: dp(110)
            padding: [dp(10), dp(6)]
            MDBoxLayout:
                size_hint_y: None
                height: dp(48)
                padding: [dp(6), 0]
                on_touch_up: if self.collide_point(*args[1].pos): app.open_quick_info()
                MDIcon:
                    icon: 'information-outline'
                    size_hint: None, None
                    size: dp(28), dp(28)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#38BDF8')
                MDLabel:
                    text: "About App"
                    valign: 'middle'
                    theme_text_color: 'Custom'
                    text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                MDIcon:
                    icon: 'chevron-right'
                    size_hint: None, None
                    size: dp(26), dp(26)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#94A3B8')
            MDBoxLayout:
                size_hint_y: None
                height: dp(48)
                padding: [dp(6), 0]
                on_touch_up: if self.collide_point(*args[1].pos): app.show_toast("Developer: Myanmar Verb Dictionary")
                MDIcon:
                    icon: 'email-outline'
                    size_hint: None, None
                    size: dp(28), dp(28)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#38BDF8')
                MDLabel:
                    text: "Contact Developer"
                    valign: 'middle'
                    theme_text_color: 'Custom'
                    text_color: hex('#FFFFFF') if app.theme_cls.theme_style == 'Dark' else hex('#0F172A')
                MDIcon:
                    icon: 'chevron-right'
                    size_hint: None, None
                    size: dp(26), dp(26)
                    pos_hint: {'center_y': 0.5}
                    theme_text_color: 'Custom'
                    text_color: hex('#94A3B8')

        MDCard:
            size_hint_y: None
            height: dp(72)
            radius: [18, 18, 18, 18]
            padding: [dp(16), dp(10)]
            md_bg_color: hex('#7E22CE')
            MDIcon:
                icon: 'star'
                font_size: sp(30)
                size_hint: None, None
                size: dp(38), dp(38)
                pos_hint: {'center_y': 0.5}
                theme_text_color: 'Custom'
                text_color: hex('#FACC15')
            MDBoxLayout:
                orientation: 'vertical'
                pos_hint: {'center_y': 0.5}
                MDLabel:
                    text: "English Verb Dictionary"
                    bold: True
                    font_size: sp(16)
                    theme_text_color: 'Custom'
                    text_color: 1, 1, 1, 1
                MDLabel:
                    text: "Version 1.0.0"
                    font_size: sp(12.5)
                    theme_text_color: 'Custom'
                    text_color: hex('#E9D5FF')
"""


class HomeScreen(MDScreen):
    pass


class SearchScreen(MDScreen):
    pass


class DetailsScreen(MDScreen):
    pass


class FavoritesScreen(MDScreen):
    pass


class HistoryScreen(MDScreen):
    pass


class SettingsScreen(MDScreen):
    pass


class VerbResultCard(MDCard):
    entry_id = NumericProperty(0)
    v1_display = StringProperty("")
    forms_compact = StringProperty("")
    meaning_short = StringProperty("")
    v1 = StringProperty("")
    v2 = StringProperty("")
    v3 = StringProperty("")
    v4 = StringProperty("")
    meaning_full = StringProperty("")
    is_selected = BooleanProperty(False)

    def get_payload(self):
        return {
            "entry_id": self.entry_id,
            "v1_display": self.v1_display,
            "v1": self.v1,
            "v2": self.v2,
            "v3": self.v3,
            "v4": self.v4,
            "meaning_full": self.meaning_full,
        }


class SimpleWordRow(MDCard):
    entry_id = NumericProperty(0)
    v1 = StringProperty("")
    v2 = StringProperty("")
    v3 = StringProperty("")
    v4 = StringProperty("")
    meaning_short = StringProperty("")
    meaning_full = StringProperty("")
    date_text = StringProperty("")
    leading_icon = StringProperty("star")

    def get_payload(self):
        return {
            "entry_id": self.entry_id,
            "v1_display": self.v1,
            "v1": self.v1,
            "v2": self.v2,
            "v3": self.v3,
            "v4": self.v4,
            "meaning_full": self.meaning_full,
        }


class VerbDictMDApp(MDApp):
    font_name = StringProperty("Roboto")
    appearance_mode = StringProperty("dark")
    enable_sound = BooleanProperty(True)
    show_example_sentence = BooleanProperty(True)
    keep_history = BooleanProperty(True)

    current_entry_id = NumericProperty(0)
    current_v1_display = StringProperty("")
    current_v1 = StringProperty("")
    current_v2 = StringProperty("")
    current_v3 = StringProperty("")
    current_v4 = StringProperty("")
    current_meaning = StringProperty("")
    current_is_fav = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.all_verbs = []
        self.favorites = []
        self.history = []
        self.search_event = None
        self.prev_screen = "search"
        self.dialog = None
        self.sm = None

    def build(self):
        self.title = "English Verb Dictionary"
        self.theme_cls.primary_palette = "Blue"
        self.theme_cls.theme_style = "Dark"

        if os.path.exists(FONT_FILE):
            LabelBase.register(name="MyanmarFont", fn_regular=FONT_FILE)
            self.font_name = "MyanmarFont"

        Builder.load_string(KV)
        self.load_state()

        self.sm = ScreenManager()
        for scr in (
            HomeScreen(),
            SearchScreen(),
            DetailsScreen(),
            FavoritesScreen(),
            HistoryScreen(),
            SettingsScreen(),
        ):
            self.sm.add_widget(scr)

        Clock.schedule_once(self.load_json_data, 0.1)
        return self.sm

    def load_state(self):
        if not os.path.exists(STATE_FILE):
            return
        try:
            with open(STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.favorites = data.get("favorites", [])
            self.history = data.get("history", [])
            settings = data.get("settings", {})
            self.enable_sound = settings.get("enable_sound", True)
            self.show_example_sentence = settings.get("show_example_sentence", True)
            self.keep_history = settings.get("keep_history", True)
            self.set_appearance_mode(settings.get("appearance_mode", "dark"), save=False)
        except Exception:
            pass

    def save_state(self):
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "favorites": self.favorites,
                    "history": self.history,
                    "settings": {
                        "appearance_mode": self.appearance_mode,
                        "enable_sound": self.enable_sound,
                        "show_example_sentence": self.show_example_sentence,
                        "keep_history": self.keep_history,
                    },
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

    def load_json_data(self, dt):
        if not os.path.exists(JSON_PATH):
            self.sm.get_screen("home").ids.home_subtitle.text = "JSON file not found!"
            return

        with open(JSON_PATH, "r", encoding="utf-8") as f:
            raw_data = json.load(f)

        verbs_list = raw_data.get("verbs", [])
        processed = []
        for idx, item in enumerate(verbs_list):
            v1 = item.get("v1", "")
            v2 = item.get("v2", "")
            v3 = item.get("v3", "")
            v4 = item.get("v4", "")
            sense = item.get("sense_no")
            meaning = item.get("meaning_mm", "").strip()
            v1_title = f"{v1} (Sense {sense})" if sense else v1
            meaning_display = meaning if meaning else "(မြန်မာအဓိပ္ပာယ် မရှိသေးပါ)"
            processed.append({
                "entry_id": item.get("entry_id", idx + 1),
                "v1_display": v1_title,
                "forms_compact": f"V1: {v1}  V2: {v2}  V3: {v3}  V4: {v4}",
                "meaning_short": meaning_display.replace("\n", " "),
                "v1": v1,
                "v2": v2,
                "v3": v3,
                "v4": v4,
                "meaning_full": meaning_display,
                "search_blob": f"{v1} {v2} {v3} {v4} {meaning}".lower(),
            })

        self.all_verbs = processed
        self.sm.get_screen("home").ids.home_subtitle.text = (
            f"Verb 1 to 4  -  {len(self.all_verbs):,} Verbs"
        )
        self.refresh_lists()

    def switch_screen(self, name):
        self.sm.current = name
        if name in ("favorites", "history"):
            self.refresh_lists()

    def go_to_search(self, query=""):
        scr = self.sm.get_screen("search")
        scr.ids.search_box.text = query
        self.sm.current = "search"
        self.perform_search(query)

    def on_search_text(self, query):
        if self.search_event:
            self.search_event.cancel()
        self.search_event = Clock.schedule_once(lambda dt: self.perform_search(query), 0.2)

    def perform_search(self, query):
        q = query.strip().lower()
        if not q:
            results = self.all_verbs[:200]
            total = len(self.all_verbs)
        else:
            exact, partial = [], []
            for item in self.all_verbs:
                if q in (item["v1"].lower(), item["v2"].lower(), item["v3"].lower(), item["v4"].lower()):
                    exact.append(item)
                elif q in item["search_blob"]:
                    partial.append(item)
            results = (exact + partial)[:300]
            total = len(exact) + len(partial)

        rv = self.sm.get_screen("search").ids.rv_search
        rv.data = [
            {**{k: v for k, v in item.items() if k != "search_blob"}, "is_selected": idx == 0 and bool(q)}
            for idx, item in enumerate(results)
        ]
        rv.scroll_y = 1
        self.sm.get_screen("search").ids.result_count_lbl.text = f"{total:,} words"

    def open_verb_details(self, payload):
        if not payload:
            return
        self.prev_screen = self.sm.current if self.sm.current != "details" else "search"
        self.current_entry_id = payload.get("entry_id", 0)
        self.current_v1_display = payload.get("v1_display", payload.get("v1", ""))
        self.current_v1 = payload.get("v1", "")
        self.current_v2 = payload.get("v2", "")
        self.current_v3 = payload.get("v3", "")
        self.current_v4 = payload.get("v4", "")
        self.current_meaning = payload.get("meaning_full", "")
        self.current_is_fav = any(f.get("v1") == self.current_v1 for f in self.favorites)

        if self.keep_history and self.current_v1:
            today = datetime.now().strftime("%b %d")
            self.history = [h for h in self.history if h.get("v1") != self.current_v1]
            self.history.insert(0, {
                "entry_id": self.current_entry_id,
                "v1": self.current_v1,
                "v2": self.current_v2,
                "v3": self.current_v3,
                "v4": self.current_v4,
                "meaning_short": self.current_meaning.replace("\n", " "),
                "meaning_full": self.current_meaning,
                "date_text": today,
            })
            self.history = self.history[:100]
            self.save_state()

        self.sm.current = "details"

    def go_back_from_details(self):
        self.sm.current = self.prev_screen

    def toggle_favorite_current(self):
        if not self.current_v1:
            return
        if any(f.get("v1") == self.current_v1 for f in self.favorites):
            self.favorites = [f for f in self.favorites if f.get("v1") != self.current_v1]
            self.current_is_fav = False
            self.show_toast("Removed from Favorites")
        else:
            self.favorites.insert(0, {
                "entry_id": self.current_entry_id,
                "v1": self.current_v1,
                "v2": self.current_v2,
                "v3": self.current_v3,
                "v4": self.current_v4,
                "meaning_short": self.current_meaning.replace("\n", " "),
                "meaning_full": self.current_meaning,
            })
            self.current_is_fav = True
            self.show_toast("Added to Favorites")
        self.save_state()
        self.refresh_lists()

    def refresh_lists(self):
        self.sm.get_screen("favorites").ids.rv_fav.data = [
            {**item, "leading_icon": "star", "date_text": ""} for item in self.favorites
        ]
        self.sm.get_screen("history").ids.rv_hist.data = [
            {**item, "leading_icon": "history"} for item in self.history
        ]

    def clear_favorites(self):
        self.favorites = []
        self.current_is_fav = False
        self.save_state()
        self.refresh_lists()

    def clear_history(self):
        self.history = []
        self.save_state()
        self.refresh_lists()

    def set_appearance_mode(self, mode, save=True):
        self.appearance_mode = mode
        if mode == "light":
            self.theme_cls.theme_style = "Light"
        elif mode == "dark":
            self.theme_cls.theme_style = "Dark"
        else:
            hour = datetime.now().hour
            self.theme_cls.theme_style = "Dark" if (hour >= 18 or hour < 6) else "Light"
        if save:
            self.save_state()

    def toggle_dark_light(self):
        self.set_appearance_mode("light" if self.theme_cls.theme_style == "Dark" else "dark")

    def set_setting(self, key, value):
        setattr(self, key, bool(value))
        self.save_state()

    def speak_word(self, word):
        if not self.enable_sound or not word:
            return
        try:
            from plyer import tts
            tts.speak(word)
        except Exception:
            self.show_toast(f"Pronunciation: {word}")

    def share_current_verb(self):
        text = (
            f"{self.current_v1}\n"
            f"V1: {self.current_v1} | V2: {self.current_v2} | "
            f"V3: {self.current_v3} | V4: {self.current_v4}\n"
            f"{self.current_meaning}"
        )
        try:
            from kivy.core.clipboard import Clipboard
            Clipboard.copy(text)
            self.show_toast("Copied to clipboard for sharing")
        except Exception:
            pass

    def open_quick_info(self):
        self.show_toast("English Verb Dictionary v1.0.0 (Offline V1-V4)")

    def show_toast(self, message):
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(text=message)
        self.dialog.open()


if __name__ == "__main__":
    Window.softinput_mode = "below_target"
    VerbDictMDApp().run()
