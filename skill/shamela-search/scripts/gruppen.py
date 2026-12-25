"""Eight subject groups made from the 40 Shamela categories."""
G={'quran':[3,4,5],'hadith':[6,7,8,9,10],'fiqh':list(range(11,23)),'aqida':[1,2],'adab':[23],'history':[24,25,26,27,28],'language':[29,30,31,32,33,34,35],'general':[36,37,38,39,40]}
VON={r:g for g,L in G.items() for r in L}
