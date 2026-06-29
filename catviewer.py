import io
import os
import base64;
import json;
import requests;
import PySimpleGUI as sg;
from PIL import Image
from serviceoptions import CatServiceApiOptions

class CatViewer:
  __imageB64=None;
  __wHeight = 0;
  __wWidth = 0;
  __wTitle = "";
  __wTheme = "";
  __wAutoResize = False
  __service = None;
  # __currentImageIsGif = False
  def __init__(
      self, 
      width = 500, 
      height = 500, 
      title = "Cat Viewer", 
      theme = "Dark Brown",
      service: CatServiceApiOptions = CatServiceApiOptions.CATAAS
    ):
    self.__wWidth = width;
    self.__wHeight = height;
    self.__wTitle = title;
    self.__wTheme = theme;
    self.__service = service
    self.__config();

  def __config(self):
    sg.theme(self.__wTheme);
    self.layout = [
      [sg.Text("Selecione qual API usar:")],
      [
        sg.Radio("Cataas API", 'radio-btn', key="cataas", enable_events=True, default=True), 
        sg.Radio("TheCatAPI", 'radio-btn', key="thecatapi",enable_events=True)
      ],
      [sg.Button("Buscar"), sg.Button("Sair")],
      [sg.Text(key="-WAITING-")],
      [sg.Image(key="-IMG-")]
    ];
    self.window = sg.Window(
      self.__wTitle, 
      size=(self.__wWidth, self.__wHeight), 
      element_justification='center'
    ).layout(self.layout)

  def render(self):
    while True:
      event, values = self.window.read(timeout=100);
      if event in (sg.WIN_CLOSED, "Fechar", "Sair"):
        break;
      if event in ("Buscar"):
        if self.__imageB64:
          self.hide_image();
        self.show_waiting()
        self.__imageB64 = self.get_random_b64_cat_image();
        self.hide_waiting();
        self.show_image();
      if values["cataas"]:
        # print("cataas selecionado");
        self.__service = CatServiceApiOptions.CATAAS;
      if values["thecatapi"]:
        # print("thecatapi selecionado");
        self.__service = CatServiceApiOptions.THECATAPI;
      # if event in ("cataas", "thecatapi", "Cataas API"):
        # print("mudando de API");
    self.window.close();
  
  def __get_random_image_b64_from_caatas(self):
    self.__wAutoResize = True;
    service_url = self.__service.value;
    # print(service_url);
    # Esse serviço retorna uma imagem diretamente
    img_bytes = requests.get(service_url, stream=True).content;
    img = Image.open(io.BytesIO(img_bytes))
    buf = io.BytesIO()
    img.save(buf, format="PNG") # pysimplegui não funciona com jpeg
    self.set_window_size(width=img.width, height=img.height)
    print(f"ext: {img.get_format_mimetype()}, width: {img.width}, height: {img.height}")
    return base64.b64encode(buf.getvalue());
    
  def __get_random_image_b64_from_thecatapi(self):
    self.__wAutoResize = True;
    b64 = None;
    service_url = self.__service.value;
    # Esse serviço retorna um json com a url da imagem
    # [{id: str, url: str, width: int, height: int}]
    service_content_json = requests.get(service_url).content;
    result = json.loads(service_content_json);
    width = result[0].get("width");
    height = result[0].get("height");
    ext = os.path.splitext(result[0].get("url"))[1];
    if "url" in result[0]:
      image_url = result[0].get("url");
      image_bytes = requests.get(image_url, stream=True).content;
      image_ext = os.path.splitext(image_url)[1];
      # se for jpeg ou jpg, faz conversao para png
      # senao usa diretamente
      if image_ext == ".jpg" or image_ext == ".jpeg":
        img = Image.open(io.BytesIO(image_bytes));
        buf = io.BytesIO()
        img.save(buf, format="PNG");
        b64 = base64.b64encode(buf.getvalue());
        # self.__currentImageIsGif = False;
      # elif image_ext == '.gif':
      #   self.__currentImageIsGif = True
      else:
        b64 = base64.b64encode(image_bytes);
        # self.__currentImageIsGif = False;
      # print(image_ext);
      # img = Image.open(io.BytesIO())
    else:
      print("não ha url");
    if "width" in result[0] and "height" in result[0]:
      image_height = result[0].get("height");
      image_width = result[0].get("width");
      self.set_window_size(image_width, image_height);
    print(f"ext: {ext}, width: {width}, height: {height}")
    return b64;
  
  def get_random_b64_cat_image(self):
    if self.__service == CatServiceApiOptions.THECATAPI:
      print("buscando via api thecatapi")
      return self.__get_random_image_b64_from_thecatapi();
    elif self.__service == CatServiceApiOptions.CATAAS:
      print("buscando via api cataas")
      return self.__get_random_image_b64_from_caatas();

  def show_image(self):
    if self.__wAutoResize == True:
      self.window["-IMG-"].update(data=self.__imageB64);
    else:
      self.window["-IMG-"].update(data=self.__imageB64, zoom=2, subsample=3);
  
  def hide_image(self):
    self.window["-IMG-"].update(data=None);
    # print("ocultando imagem")
    # self.window()
  
  def show_waiting(self):
    if(self.__imageB64):
      self.window["-WAITING-"].update("Buscando mais um gatinho...");
    else:
      self.window["-WAITING-"].update("Buscando um gatinho...");
    self.window.refresh();
  
  def hide_waiting(self):
    self.window["-WAITING-"].update("");
    self.window.refresh();

  def set_window_size(self, width, height):
    self.window.size = (width, height);