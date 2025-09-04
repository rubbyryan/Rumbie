from transformers import Wav2Vec2Model
import torchaudio

model = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base-960h")
feature_extractor = Wav2Vec2FeatureExtractor.from_pretrained("facebook/wav2vec2-base-960h")

# Process audio file
audio, sr = torchaudio.load("scream.wav")
inputs = feature_extractor(audio, sampling_rate=sr, return_tensors="pt")
features = model(**inputs).last_hidden_state