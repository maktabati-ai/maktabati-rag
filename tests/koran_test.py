import sys, os, glob, collections, time, numpy as np, pyarrow.parquet as pq
sys.path.insert(0, os.path.expanduser('~/rag/v2'))
from koran import *; from text import tok, laengen
K = lies_koran(); H = os.path.expanduser('~/rag/')
alt = {}
for f in sorted(glob.glob(H + 'arbeit/chunks/chunks-*.parquet'))[-1:]:
    for x in pq.read_table(f, columns=['surah_num', 'ayah_num', 'text', 'source']).to_pylist():
        if x['surah_num']: alt[x['surah_num'], x['ayah_num']] = x['text']
n = laengen([k['text_search'] for k in K]); by = {(k['surah'], k['ayah']): k for k in K}
print('Eintraege', len(K), 'eindeutige IDs', len({k['id'] for k in K}), 'Suren', len({k['surah'] for k in K}), '| gleiche Zaehlung wie Version 1:', sum(x in by for x in alt), 'von', len(alt))
i = int(np.argmax(n)); print('laengste Ayah', K[i]['citation'], n[i], 'Token | Suchtext schon ohne Zeichen:', sum(suchtext(k['text_search']) == k['text_search'] for k in K), '| Beispiel', K[7]['citation'], K[7]['text'], K[7]['source'], '|', by[2, 104]['text_search'][:40])
print('wortgleiche Verse', sum(v - 1 for v in collections.Counter(k['text_search'] for k in K).values() if v > 1))
F = [('ما هي آية الكرسي', {(2,255)}), ('كتابة الدين إلى أجل مسمى', {(2,282)}), ('Wer hat Anspruch auf die Zakat?', {(9,60)}), ('Wie führt man die Gebetswaschung durch?', {(5,6)}), ('There is no compulsion in religion', {(2,256)}), ('Whoever kills one soul it is as if he killed all mankind', {(5,32)}),
 ('Ramazan ayında oruç tutmak', {(2,185),(2,183)}), ('Domuz eti yemek haram mı', {(2,173),(5,3),(6,145),(16,115)}), ('نیکی به پدر و مادر', {(17,23),(31,14),(46,15),(29,8),(4,36)}), ('خانه عنکبوت سست ترین خانه ها', {(29,41)}), ('We created you from male and female and made you nations and tribes', {(49,13)}),
 ('Die Biene und der Honig als Heilung', {(16,68),(16,69)}), ('Allah is the light of the heavens and the earth', {(24,35)}), ('Miras payları çocuklar', {(4,11)}), ('ازدواج با چهار زن و عدالت', {(4,3)}), ('Mit der Erschwernis kommt Erleichterung', {(94,5),(94,6),(65,7)}), ('الصبر عند المصيبة إنا لله وإنا إليه راجعون', {(2,156),(2,155)}), ('Wine and gambling are Satan\'s work', {(5,90),(5,91),(2,219)})]
import torch; from sentence_transformers import SentenceTransformer
m = max(glob.glob(os.path.expanduser('~/.cache/huggingface/hub/models--nvidia--Nemotron-3-Embed-1B-BF16/snapshots/*')), key=lambda d: len(os.listdir(d)))
st = SentenceTransformer(m, device='cuda:1', model_kwargs={'dtype': torch.bfloat16}, local_files_only=True); e = lambda T: st.encode(T, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
q = e(['query: ' + suchtext(x) for x, _ in F]); G = {}
for v, X in (('nur Ayah', [k['text_search'] for k in K]), ('mit Surenname', [kopf_koran(k) + '\n' + k['text_search'] for k in K])):
    L = np.argsort(-(q @ e(['passage: ' + x for x in X]).T), axis=1); G[v] = [next(r for r, j in enumerate(l, 1) if (K[j]['surah'], K[j]['ayah']) in z) for l, (_, z) in zip(L, F)]
    print(v, 'Platz 1:', sum(r == 1 for r in G[v]), 'Top 5:', sum(r <= 5 for r in G[v]), 'von', len(F))
for i, (x, z) in enumerate(F): print(f"{G['nur Ayah'][i]:5d} {G['mit Surenname'][i]:5d}  {x}")
