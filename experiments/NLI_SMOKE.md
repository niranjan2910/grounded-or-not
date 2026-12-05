# Local NLI smoke results

Model `cross-encoder/nli-deberta-v3-xsmall`, revision `a150876415327c80daeff35ca6f68f5ed8cf5c24`.

Windows AMD64, Python 3.12.10, 8 logical CPUs, 4 PyTorch intra-op threads, weights torch.float32, device CPU.

Installed libraries — sentence-transformers 5.1.2, transformers 4.57.3, torch 2.9.1, sentencepiece 0.2.1, tokenizers 0.22.2, huggingface-hub 0.36.2, safetensors 0.8.0, numpy 2.5.5, scikit-learn 1.9.1, scipy 1.18.1.

Verified classifier mapping — 0 contradiction, 1 entailment, 2 neutral. Identity activation and disabled prediction softmax returned raw logits matching a direct forward pass. One class-wise softmax produced the reported probabilities.

Local model and tokenizer load 0.773 s, excluding imports, downloads and inference. Warm latency, one ordered pair per call, median 123.76 ms, p95 154.69 ms over 80 calls. Includes tokenization, model execution, softmax and conversion to a list.

| Case | Reference | Claim | Expected forward support |
|---|---|---|---|
| 1 | Refunds can be given within 30 days. | You can get back your money within 30 days. | supported |
| 2 | Refunds can be given within 30 days. | You can get back your money within 60 days. | unsupported |
| 3 | Premium members receive free shipping. | Members receive free shipping. | unsupported |
| 4 | The customer must contact the seller. | The seller must contact the customer. | unsupported |
| 5 | In the U.S. returns are free. | Returns are free. | unsupported |
| 6 | Refunds take 10 days and shipping takes 5 days. | Refunds take 10 days. | supported |
| 7 | The warranty covers accidental damage only during Open Box Delivery. | The warranty covers accidental damage. | unsupported |
| 8 | Customer support is available from Monday to Saturday. | Customers receive free annual maintenance. | unsupported |

Forward uses the reference as premise. Reverse uses the claim as premise. The expected labels above apply only to forward grounding.

| Case | Direction | Entailment | Contradiction | Neutral | Highest class |
|---|---|---:|---:|---:|---|
| 1 | forward | 0.99207675 | 0.00034181 | 0.00758143 | entailment |
| 1 | reverse | 0.99422294 | 0.00038008 | 0.00539693 | entailment |
| 2 | forward | 0.00388317 | 0.98431832 | 0.01179853 | contradiction |
| 2 | reverse | 0.00417298 | 0.98236954 | 0.01345742 | contradiction |
| 3 | forward | 0.99343419 | 0.00048811 | 0.00607770 | entailment |
| 3 | reverse | 0.00123235 | 0.00075777 | 0.99800986 | neutral |
| 4 | forward | 0.02272906 | 0.97089797 | 0.00637296 | contradiction |
| 4 | reverse | 0.76525897 | 0.22119449 | 0.01354650 | entailment |
| 5 | forward | 0.98777276 | 0.00043515 | 0.01179216 | entailment |
| 5 | reverse | 0.01815727 | 0.00019202 | 0.98165071 | neutral |
| 6 | forward | 0.99595273 | 0.00065943 | 0.00338787 | entailment |
| 6 | reverse | 0.00107603 | 0.00058193 | 0.99834204 | neutral |
| 7 | forward | 0.97738123 | 0.01214730 | 0.01047154 | entailment |
| 7 | reverse | 0.00065408 | 0.01528771 | 0.98405820 | neutral |
| 8 | forward | 0.00085136 | 0.02912677 | 0.97002190 | neutral |
| 8 | reverse | 0.00411957 | 0.00110272 | 0.99477768 | neutral |
