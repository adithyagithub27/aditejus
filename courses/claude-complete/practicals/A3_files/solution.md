# Practical A3 (worked answers, checked against the files)
1. **6 days** carry over (page 2, point 5: "Up to 6 unused annual leave days carry into the next year."); days above 6 **lapse on 31 March** (point 6). Check: opened page 2 and found both lines word for word.
2. **South**: $161,000 (Jul) -> $214,000 (Sep) = **+$53,000, +32.9%**. Others: North 123,000 -> 140,500 (+14.2%), East 87,000 -> 90,200 (+3.7%), West 150,000 -> 159,000 (+6.0%). Check: recomputed South by hand: 530000 / 1610000 = 0.329.
3. `#N/A` means VLOOKUP found no exact match for the lookup value, usually because of extra spaces. Fix: `=VLOOKUP(TRIM(E2), A2:B6, 2, FALSE)`. Check: tried it on two rows whose answer I knew.
Rule learned: ask for the quote + page (PDF), the working (numbers), and test a formula on known rows before trusting it.
