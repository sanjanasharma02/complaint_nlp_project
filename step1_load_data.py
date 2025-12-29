import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
import pip
import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt
# Load CSV once. Set low_memory=False to avoid DtypeWarning when pandas
# guesses mixed dtypes across chunks. For production specify dtype= if known.
df = pd.read_csv("rows.csv", low_memory=False)

print(df.head())
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])
print(df.columns)

# keep only the complaint text column and drop missing values
complaints = df[['Consumer complaint narrative']].dropna().copy()
print(complaints.head())
print("Total complaint texts:", complaints.shape[0])

def clean_text(text: str) -> str:
    """Lowercase, remove non-letter characters and extra spaces."""
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

# apply cleaning safely using .loc to avoid SettingWithCopy
complaints.loc[:, 'clean_complaint'] = complaints['Consumer complaint narrative'].apply(clean_text)

print(complaints[['Consumer complaint narrative', 'clean_complaint']].head())

# ensure stopwords are available; handle LookupError if not downloaded
try:
    stop_words = set(stopwords.words('english'))
except LookupError:
    nltk.download('stopwords')
    stop_words = set(stopwords.words('english'))

def remove_stopwords(text: str) -> str:
    words = text.split()
    words = [w for w in words if w not in stop_words]
    return ' '.join(words)

complaints.loc[:, 'final_complaint'] = complaints['clean_complaint'].apply(remove_stopwords)

print(complaints[['Consumer complaint narrative', 'clean_complaint', 'final_complaint']].head())
from collections import Counter
from wordcloud import WordCloud
import matplotlib.pyplot as plt

# combine all complaints
all_words = ' '.join(complaints['final_complaint'])

# most common words
word_freq = Counter(all_words.split()).most_common(10)
print("Top 10 complaint words:", word_freq)

# wordcloud
wc = WordCloud(width=800, height=400, background_color='white').generate(all_words)

plt.figure(figsize=(10,5))
plt.imshow(wc, interpolation='bilinear')
plt.axis('off')
plt.show()



