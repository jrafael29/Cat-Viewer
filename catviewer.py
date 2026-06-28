import io
import base64;
import requests;
import PySimpleGUI as sg;
from PIL import Image


class CatViewer:
  image_b64=None;
  __wHeight = 500;
  __wWidth = 500;
  __title = "Exibidor de Gato Aleatório"
  __theme = "Dark Brown"
  def __init__(self):
    sg.theme(self.__theme);
    self.layout = [
      [sg.Button("Buscar"), sg.Button("Sair")],
      [sg.Text(key="-WAITING-")],
      [sg.Image(key="-IMG-")]
    ];
    self.window = sg.Window(
      self.__title, 
      size=(self.__wWidth, self.__wHeight), 
      element_justification='center'
    ).layout(self.layout)

  def render(self):
    while True:
      event, values = self.window.read();
      if event in (sg.WIN_CLOSED, "Fechar", "Sair"):
        break;
      if event in ("Buscar"):
        if self.image_b64:
          self.hide_image();
        self.show_waiting()
        self.image_b64 = self.get_random_image_b64();
        self.hide_waiting();
        self.show_image();
    self.window.close();
  
  def get_random_image_b64(self, fromUrl = "https://cataas.com/cat"):
    img_bytes = requests.get(fromUrl, stream=True).content;
    img = Image.open(io.BytesIO(img_bytes))
    buf = io.BytesIO()
    img.save(buf, format="PNG") # pysimplegui não funciona com jpeg
    return base64.b64encode(buf.getvalue());

  def show_image(self):
    self.window["-IMG-"].update(data=self.image_b64, zoom=2, subsample=3);
  
  def hide_image(self):
    print("ocultando imagem")
    self.window["-IMG-"].update(data=None);
    # self.window()
  
  def show_waiting(self):
    if(self.image_b64):
      self.window["-WAITING-"].update("Buscando mais um gatinho...");
    else:
      self.window["-WAITING-"].update("Buscando um gatinho...");
    self.window.refresh();
  
  def hide_waiting(self):
    self.window["-WAITING-"].update("");
    self.window.refresh();