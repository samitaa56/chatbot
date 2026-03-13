from transformers import AutoTokenizer, AutoModelForQuestionAnswering, pipeline

# Example for BioBERT
model_path = "ktrapeznikov/biobert_v1.1_pubmed_squad_v2"
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForQuestionAnswering.from_pretrained(model_path)
qa_pipeline = pipeline("question-answering", model=model, tokenizer=tokenizer)

# Test it
context = "COVID-19 spreads through respiratory droplets from infected individuals."
question = "How does COVID-19 spread?"
result = qa_pipeline(question=question, context=context)
print(result["answer"])