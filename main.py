from fastapi import FastAPI
import gradio as gr

# FastAPI 앱
app = FastAPI(title="RAG Workbench")

@app.get("/")
def root():
    return {
        "message": "RAG Workbench 실행 중",
        "ui": "http://localhost:8000/ui",
        "docs": "http://localhost:8000/docs"
    }

# Gradio UI (초간단 테스트)
def test_function(text):
    return f"입력받음: {text}"

with gr.Blocks(title="RAG Workbench") as demo:
    gr.Markdown("# 🔧 RAG 워크벤치 (테스트)")
    
    with gr.Row():
        input_box = gr.Textbox(label="테스트 입력", placeholder="아무거나 입력...")
        output_box = gr.Textbox(label="결과")
    
    btn = gr.Button("실행")
    btn.click(test_function, input_box, output_box)

# Gradio를 FastAPI에 마운트
app = gr.mount_gradio_app(app, demo, path="/ui")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
