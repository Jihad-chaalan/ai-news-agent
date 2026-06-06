
from src.ui.gradio_app import create_ui

if __name__ == "__main__":
    demo = create_ui()
    demo.launch(share=False)  