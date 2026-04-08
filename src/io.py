import numpy as np
import torch
from PIL import Image, ImageOps
from PIL.PngImagePlugin import PngInfo

from comfy.cli_args import args

CURRENT_CATEGORY = "SecyudComfyUI/IO"


class SecyudLoadTextFromFile:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {"default": '', "multiline": False}),
            }
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "execute"
    CATEGORY = CURRENT_CATEGORY

    @classmethod
    def IS_CHANGED(s, file_path):
        m = hashlib.sha256()
        with open(file_path, 'rb') as f:
            m.update(f.read())
        return m.digest().hex()

    def execute(self, file_path):
        with open(file_path, "r", encoding="utf-8-sig") as f:
            content = f.read()
        return (content,)


class SecyudSaveTextToFile:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "text": ("STRING", {"default": ''}),
                "file_path": ("STRING", {"default": '', "multiline": False}),
            }
        }

    OUTPUT_NODE = True
    RETURN_TYPES = ()
    FUNCTION = "execute"
    CATEGORY = CURRENT_CATEGORY

    def execute(self, text, file_path):
        with open(file_path, "w", encoding="utf-8-sig") as f:
            f.write(text)
        return ()


class SecyudLoadImageFromFile:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "file_path": ("STRING", {"default": '', "multiline": False}),
            }
        }

    RETURN_TYPES = ("IMAGE", "MASK")
    FUNCTION = "execute"
    CATEGORY = CURRENT_CATEGORY

    def execute(self, file_path):
        i = Image.open(file_path)
        i = ImageOps.exif_transpose(i)

        image = i.convert('RGB')
        image = np.array(image).astype(np.float32) / 255.0
        image = torch.from_numpy(image)[None,]

        if 'A' in i.getbands():
            mask = np.array(i.getchannel('A')).astype(np.float32) / 255.0
            mask = 1. - torch.from_numpy(mask)
        else:
            mask = torch.zeros((64, 64), dtype=torch.float32, device="cpu")

        return (image, mask)


class SecyudSaveImageToFile:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "images": ("IMAGE", {"default": ''}),
                "file_path": ("STRING", {"default": '', "multiline": False}),
            }
        }

    OUTPUT_NODE = True
    RETURN_TYPES = ()
    FUNCTION = "execute"
    CATEGORY = CURRENT_CATEGORY

    def execute(self, images, file_path):
        for (batch_number, image) in enumerate(images):
            i = 255. * image.cpu().numpy()
            img = Image.fromarray(np.clip(i, 0, 255).astype(np.uint8))
            metadata = None
            if not args.disable_metadata:
                metadata = PngInfo()
            img.save(file_path, pnginfo=metadata, compress_level=4)

        return ()


MODULE_CONFIG = {
    "SecyudLoadTextFromFile": {"class": SecyudLoadTextFromFile, "name": "Load Text From File"},
    "SecyudSaveTextToFile": {"class": SecyudSaveTextToFile, "name": "Save Text To File"},
    "SecyudLoadImageFromFile": {"class": SecyudLoadImageFromFile, "name": "Load Image From File"},
    "SecyudSaveImageToFile": {"class": SecyudSaveImageToFile, "name": "Save Image To File"},
}
