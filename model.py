import streamlit as st
from transformers import BlipProcessor, BlipForConditionalGeneration
from PIL import Image

@st.cache_resource
def load_captioner():
    processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
    model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")
    return processor, model

def generate_caption(image_source):
    processor, model = load_captioner()
    image = Image.open(image_source).convert("RGB")
    
    # Resize the image for larger photos to save memory and speed up processing
    max_size = (1024, 1024)
    image.thumbnail(max_size, Image.Resampling.LANCZOS)
    
    # Use prompt and generation parameters to generate a more detailed caption
    # Using a prompt like "a photography of" helps the model understand that a detailed description is expected
    text_prompt = "a photography of" 
    inputs = processor(image, text=text_prompt, return_tensors="pt")
    
    out = model.generate(
        **inputs,
        max_new_tokens=120,      # Maximum number of tokens/words
        min_new_tokens=25,       # Minimum number of tokens/words to ensure a longer description
        num_beams=5,             # Use beam search for better quality
        repetition_penalty=1.2,  # Penalize repetition to avoid repeating the same word
        length_penalty=1.5       # Encourage longer sentences
    )
    caption = processor.decode(out[0], skip_special_tokens=True)
    return caption