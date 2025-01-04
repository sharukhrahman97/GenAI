from typing import Callable
import gradio as gr

examples = [
    [
        "key points (from financial aspect) to take from transcript for Coal India Limited at february 2024",
        "tell me about pins and purpose of rp2040 from datasheet provided"
    ],
]


def handle_user_message(message, history):
    return "", history + [[message, ""]]


def build_ui(
    supported_devices: list,
    supported_llm_models: list,
    supported_embedding_models: list,
    supported_rerank_models: list,
    compression_options: list,
    download_model_fn: Callable,
    apply_model_fn: Callable,
    load_doc_fn: Callable,
    run_fn: Callable,
    stop_fn: Callable,
    update_retriever_fn: Callable,
    add_prompt_fn: Callable,
    close_ui_fn:Callable
):

    with gr.Blocks(
        theme=gr.themes.Soft()
    ) as demo:
        gr.Markdown("""<h1><center>Trader Bot RAG</center></h1>""")
        close = gr.Button("Close", variant="primary")
        with gr.Tab("RAG"):
            with gr.Row():
                with gr.Column(scale=1):
                    with gr.Accordion("Model Configuration", open=True):
                        device_selector = gr.Dropdown(
                            choices=supported_devices,
                            value=supported_devices[0],
                            label="Select device",
                            info="List of devices to choose from",
                            multiselect=False,
                            interactive=True,
                        )

                        model_languages = list(supported_llm_models)
                        model_language_selector = gr.Dropdown(
                            choices=model_languages,
                            value=model_languages[0],
                            label="Select model language",
                            info="Based on language selection you'll get list of models",
                            multiselect=False,
                            interactive=True,
                        )

                        llm_model_ids = [
                            model_id
                            for model_id, model_config in supported_llm_models[
                                model_language_selector.value
                            ].items()
                            if model_config.get("rag_prompt_template")
                        ]
                        model_selector = gr.Dropdown(
                            choices=llm_model_ids,
                            value=llm_model_ids[0],
                            label="Select model",
                            info="List of llms to choose from",
                            multiselect=False,
                            interactive=True,
                        )

                        embedding_model_id = list(
                            supported_embedding_models[model_language_selector.value]
                        )
                        embedding_model_selector = gr.Dropdown(
                            choices=embedding_model_id,
                            value=embedding_model_id[0],
                            label="Select embedding model",
                            info="List of embedding models to choose from",
                            multiselect=False,
                            interactive=True,
                        )

                        rerank_model_id = list(supported_rerank_models)
                        rerank_model_selector = gr.Dropdown(
                            choices=rerank_model_id,
                            value=rerank_model_id[0],
                            label="Select rerank model",
                            info="List of rerank models to choose from",
                            multiselect=False,
                            interactive=True,
                        )

                        # model_compress = gr.CheckboxGroup(
                        #     choices=compression_options,
                        #     value=[compression_options[-1]],
                        #     label="Compression",
                        #     info="Compress the original models",
                        # )
                        model_compress = gr.Radio(
                            choices=compression_options,
                            value=compression_options[-1],
                            label="Compression",
                            info="Compress the original models",
                        )

                        awq = gr.Checkbox(
                            value=False,
                            label="Enable AWQ",
                            interactive=True,
                            info="(AWQ) is an algorithm that tunes model weights for more accurate INT4 compression.",
                        )

                        download_model_config = gr.Button("Download", variant="primary")
                        apply_model_config = gr.Button("Apply", variant="primary")

                with gr.Column(scale=1):

                    with gr.Accordion("Vector Store Configuration", open=True):
                        # pick_directory = gr.Checkbox(
                        #     value=True,
                        #     label="Pick directory",
                        #     interactive=True,
                        #     info="Whether to pick directory or multiple files",
                        # )
                        docs = gr.File(
                            label="Pick kb files",
                            file_count="multiple",
                            file_types=[
                                ".pdf",
                            ],
                        )

                        load_docs = gr.Button("Build Vector Store", variant="primary")

                    with gr.Accordion("Retriever Configuration", open=True):
                        with gr.Row():
                            with gr.Column():
                                with gr.Row():
                                    do_rerank = gr.Checkbox(
                                        value=True,
                                        label="Rerank searching result",
                                        interactive=True,
                                    )
                            with gr.Column():
                                with gr.Row():
                                    vector_rerank_top_n = gr.Slider(
                                        1,
                                        10,
                                        value=2,
                                        step=1,
                                        label="Rerank top n",
                                        info="Number of rerank results",
                                        interactive=True,
                                    )
                            with gr.Column():
                                with gr.Row():
                                    vector_search_top_k = gr.Slider(
                                        1,
                                        50,
                                        value=10,
                                        step=1,
                                        label="Search top k",
                                        info="Search top k must >= Rerank top n",
                                        interactive=True,
                                    )

                with gr.Column(scale=4):
                    chatbot = gr.Chatbot(
                        height=600,
                        label="Input Query",
                    )
                    with gr.Row():
                        with gr.Column():
                            with gr.Row():
                                msg = gr.Textbox(
                                    label="QA Message Box",
                                    placeholder="Chat Message Box",
                                    show_label=False,
                                    container=False,
                                )
                        with gr.Column():
                            with gr.Row():
                                submit = gr.Button("Submit", variant="primary")
                                stop = gr.Button("Stop", variant="stop")
                                clear = gr.Button("Clear")
                                add_prompt = gr.Button("Add Prompt")
                    gr.Examples(
                        examples,
                        inputs=msg,
                        label="Click on any example and press the 'Submit' button",
                    )
                with gr.Column(scale=1):
                    with gr.Accordion("Generation Configuration", open=True):
                        with gr.Row():
                            with gr.Column():
                                with gr.Row():
                                    temperature = gr.Slider(
                                        label="Temperature",
                                        value=0.1,
                                        minimum=0.0,
                                        maximum=1.0,
                                        step=0.1,
                                        interactive=True,
                                        info="Higher values produce more diverse outputs",
                                    )
                            with gr.Column():
                                with gr.Row():
                                    top_p = gr.Slider(
                                        label="Top-p (nucleus sampling)",
                                        value=1.0,
                                        minimum=0.0,
                                        maximum=1,
                                        step=0.01,
                                        interactive=True,
                                        info=(
                                            "Sample from the smallest possible set of tokens whose cumulative probability "
                                            "exceeds top_p. Set to 1 to disable and sample from all tokens."
                                        ),
                                    )
                            with gr.Column():
                                with gr.Row():
                                    top_k = gr.Slider(
                                        label="Top-k",
                                        value=50,
                                        minimum=0.0,
                                        maximum=200,
                                        step=1,
                                        interactive=True,
                                        info="Sample from a shortlist of top-k tokens — 0 to disable and sample from all tokens.",
                                    )
                            with gr.Column():
                                with gr.Row():
                                    repetition_penalty = gr.Slider(
                                        label="Repetition Penalty",
                                        value=1.1,
                                        minimum=1.0,
                                        maximum=2.0,
                                        step=0.1,
                                        interactive=True,
                                        info="Penalize repetition — 1.0 to disable.",
                                    )
                            with gr.Column():
                                with gr.Row():
                                    do_rag = gr.Checkbox(
                                        value=True,
                                        label="RAG is ON",
                                        interactive=True,
                                        info="Whether to do RAG for generation",
                                    )
        with gr.Tab("Prompts"):
            with gr.Column():
                with gr.Row():
                    prev_prompts = gr.Button("Prev", variant="primary")
                    refresh_prompts = gr.Button("Refresh", variant="primary")
                    next_prompts = gr.Button("Next", variant="primary")

            prompts = gr.Dataframe(
                value=[
                    ["sha", 12, "male"],
                    ["rag", 12, "female"],
                ],
                headers=["name", "age", "gender"],
                datatype=["str", "number", "str"],
            )
        with gr.Tab("Documents"):
            with gr.Column():
                with gr.Row():
                    prev_documents = gr.Button("Prev", variant="primary")
                    refresh_documents = gr.Button("Refresh", variant="primary")
                    next_documents = gr.Button("Next", variant="primary")
            documents = gr.Dataframe(
                headers=["name", "age", "gender"],
                datatype=["str", "number", "str"],
                row_count=5,
                col_count=(3, "fixed"),
            )

        def update_model_selector(language):
            llm_model_ids = [
                model_id
                for model_id, model_config in supported_llm_models[language].items()
                if model_config.get("rag_prompt_template")
            ]
            embedding_model_id = list(supported_embedding_models[language])
            return [
                gr.Dropdown(
                    choices=llm_model_ids,
                    value=llm_model_ids[0] if llm_model_ids else None,
                ),
                gr.Dropdown(
                    choices=embedding_model_id,
                    value=embedding_model_id[0] if embedding_model_id else None,
                ),
            ]

        def update_awq(options):
            if compression_options[-1] == options:
                return gr.Checkbox(value=True, interactive=True)
            else:
                return gr.Checkbox(value=False, interactive=False)

        model_language_selector.change(
            fn=update_model_selector,
            inputs=model_language_selector,
            outputs=[model_selector, embedding_model_selector],
        )

        model_compress.change(fn=update_awq, inputs=model_compress, outputs=awq)

        # model config
        download_model_config.click(
            fn=download_model_fn,
            inputs=[
                model_language_selector,
                model_selector,
                embedding_model_selector,
                rerank_model_selector,
                model_compress,
                awq,
            ],
            queue=True,
        )

        # model config
        apply_model_config.click(
            fn=apply_model_fn,
            inputs=[
                device_selector,
                model_language_selector,
                model_selector,
                embedding_model_selector,
                rerank_model_selector,
                model_compress,
                awq,
            ],
            queue=True,
        )

        # vector store config
        load_docs.click(
            fn=load_doc_fn,
            inputs=[docs],
            # outputs=[vector_store_status],
            queue=False,
        ).then(
            fn=update_retriever_fn,
            inputs=[vector_search_top_k, vector_rerank_top_n, do_rerank],
            queue=False,
        ).then(
            fn=docs.clear()
        )

        # Vector retriever config
        vector_search_top_k.release(
            fn=update_retriever_fn,
            inputs=[vector_search_top_k, vector_rerank_top_n, do_rerank],
        )
        vector_rerank_top_n.release(
            fn=update_retriever_fn,
            inputs=[vector_search_top_k, vector_rerank_top_n, do_rerank],
        )
        do_rerank.change(
            fn=update_retriever_fn,
            inputs=[vector_search_top_k, vector_rerank_top_n, do_rerank],
        )

        # chatbot actions & generation configuration
        submit_event = msg.submit(
            fn=handle_user_message,
            inputs=[msg, chatbot],
            outputs=[msg, chatbot],
            queue=False,
        ).then(
            fn=run_fn,
            inputs=[chatbot, temperature, top_p, top_k, repetition_penalty, do_rag],
            outputs=[chatbot],
            queue=True,
        )
        submit_click_event = submit.click(
            fn=handle_user_message,
            inputs=[msg, chatbot],
            outputs=[msg, chatbot],
            queue=False,
        ).then(
            fn=run_fn,
            inputs=[chatbot, temperature, top_p, top_k, repetition_penalty, do_rag],
            outputs=[chatbot],
            queue=True,
        )
        stop.click(
            fn=stop_fn,
            inputs=None,
            outputs=None,
            cancels=[submit_event, submit_click_event],
            queue=False,
        )
        clear.click(lambda: None, None, chatbot, queue=False)
        
        close.click(
            fn=close_ui_fn,
            inputs=None,
            outputs=None,
        )

        # TODO use postgress to store prompt
        add_prompt.click(
            fn=add_prompt_fn,
            inputs=[msg],
            # outputs=[vector_store_status],
            queue=False,
        )

    return demo


# driver

# from llm_config import (
#     SUPPORTED_EMBEDDING_MODELS,
#     SUPPORTED_RERANK_MODELS,
#     SUPPORTED_LLM_MODELS,
#     compression_options,
# )


# def do_nothing(*args):
#     print(args)
#     pass


# if __name__ == "__main__":
#     ui = build_ui(
#         supported_devices=["AUTO", "CPU"],
#         supported_llm_models=SUPPORTED_LLM_MODELS,
#         supported_rerank_models=SUPPORTED_RERANK_MODELS,
#         supported_embedding_models=SUPPORTED_EMBEDDING_MODELS,
#         compression_options=compression_options,
#         download_model_fn=do_nothing,
#         apply_model_fn=do_nothing,
#         load_doc_fn=do_nothing,
#         run_fn=do_nothing,
#         stop_fn=do_nothing,
#         update_retriever_fn=do_nothing,
#         add_prompt_fn=do_nothing,
#         close_ui_fn=do_nothing,
#     )
#     ui.queue().launch(inline=False, inbrowser=True)
