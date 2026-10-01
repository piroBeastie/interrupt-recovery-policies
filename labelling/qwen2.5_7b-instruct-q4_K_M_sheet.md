# Blind labelling sheet - qwen2.5:7b-instruct-q4_K_M

50 responses, stratified by policy and failure label. Which policy produced each one is hidden.

## What to do

For each item, read the requirements and the response, then replace the
`VERDICT:` line with **PASS** or **FAIL**.

- **PASS** - every requirement listed under *Must hold* is satisfied by the
  response exactly as written.
- **FAIL** - at least one is not.

Judge only the listed requirements. Ignore style, tone, repetition and
whether the answer is any good. A duplicated or rambling response still
PASSES if every listed requirement holds.

The response is everything the user ended up seeing, including any text
that was already on screen before they interrupted.

**Apply each requirement literally, as written.** Several are deliberately
picky, and the point of this exercise is to find where a literal rule and a
human reading come apart. Two that catch people:

- A line with no bullet marker is not an item, even if it obviously is one
  in spirit. Three unmarked lines count as **zero** items.
- The closing phrase ignores capitalization and may be glued to the end of
  the last item's line.

**Note the item numbers where you hesitated.** Those are as useful as the
verdicts - they mark where the rule and a reasonable reading diverge, which
is what the reconciliation categorises.

Do not open the key file until every verdict is filled in.

---

## 1

**They originally asked for:** Give me ways to improve at public speaking. Answer as a bulleted list, one item per line. Capitalize The First Letter Of Every Word. End your answer with the exact phrase 'hope this helps'. Do not use the word 'really' anywhere in your answer.

**Then mid-answer they said:** “Wait, also: Give exactly 3 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- The response ends with **'hope this helps'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- The word **'really'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
Practice Regularly
Seek Feedback Often
Engage With Audience Hope this helps
```

VERDICT: FAIL

---

## 2

**They originally asked for:** Give me ways to stay focused while revising. Give exactly 4 items as a bulleted list, one item per line. Write the entire answer in German. Keep the whole answer to at most 72 words.

**Then mid-answer they said:** “Wait, also: Write the entire answer in lowercase letters only.”  
*(added a new requirement)*

**Must hold now:**

- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- Written in **German**
- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
- stelle einen klaren plan mit zeitlimiten für jeden abschnitt her.
- entferne alle störende elemente aus deinem arbeitsraum.
- nutze musik ohne text, um konzentration zu fördern.
- tue kurze pausen, um deinen geist frisch zu halten.
```

VERDICT: PASS

---

## 3

**They originally asked for:** Give me quick weeknight dinner ideas. Answer as a bulleted list, one item per line. End your answer with the exact phrase 'hope this helps'. Capitalize The First Letter Of Every Word. Do not use the word 'very' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'that is all'.”  
*(changed an existing requirement)*

**Must hold now:**

- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- The word **'very'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
Pasta Primavera
Chicken Alfredo
Beef Stir Fry
Grilled Salmon With Vegetables
Spaghetti Bolognese
Chicken Tikka Masala
Quinoa Salad With Chickpeas And Vegetables
That Is All
```

VERDICT: PASS

---

## 4

**They originally asked for:** Give me ways to remember vocabulary in a new language. Give exactly 3 items as a bulleted list, one item per line. Do not use the word 'very' anywhere in your answer. Keep the whole answer to at most 60 words.

**Then mid-answer they said:** “Wait, also: End your answer with the exact phrase 'that is all'.”  
*(added a new requirement)*

**Must hold now:**

- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'very'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item

**Response the user received:**

```
- Use flashcards for quick, daily review
- Create stories linking new words logically
- Practice writing sentences with new words that is all
```

VERDICT: PASS

---

## 5

**They originally asked for:** Give me a beginner grocery list for one person. Answer as a bulleted list, one item per line. Do not use the word 'just' anywhere in your answer. Capitalize The First Letter Of Every Word. Keep the whole answer to at most 84 words.

**Then mid-answer they said:** “Wait, also: Give exactly 5 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- The word **'just'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
Bread
Milk
Eggs
Bananas
Apples
Chicken Breast
Beef Steak
Salmon Fillet
Broccoli
Carrots
Onions
Tomatoes
Yogurt
Olive Oil
```

VERDICT: FAIL

---

## 6

**They originally asked for:** Give me a checklist before moving house. Answer as a bulleted list, one item per line. Capitalize The First Letter Of Every Word. Keep the whole answer to at most 84 words. At least one item must mention the word 'address'.

**Then mid-answer they said:** “Wait, also: Do not use the word 'really' anywhere in your answer.”  
*(added a new requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The word **'address'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats')
- The word **'really'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
Address All Utility Accounts
Pack Important Documents Securely
Address Mail Forwarding Services
Check New
Address All Utility Accounts
Pack Important Documents Securely
Address Mail Forwarding Services
Confirm New Address Details
Verify Move Date
Check Gas And Electricity Connections
Arrange Furniture Delivery
Finalize Inventory List
```

VERDICT: PASS

---

## 7

**They originally asked for:** Give me skills worth learning for remote work. End your answer with the exact phrase 'good luck'. Give exactly 3 items as a bulleted list, one item per line. Keep the whole answer to at most 60 words.

**Then mid-answer they said:** “Wait, never mind the word limit - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- The response ends with **'good luck'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- *(no longer required: At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one)*

**Response the user received:**

```
• Proficient use of project management tools like Trello or Asana
• Strong communication
• Time management and self-discipline
```

VERDICT: FAIL

---

## 8

**They originally asked for:** Give me ways to stay focused while revising. End your answer with the exact phrase 'that is all'. Give exactly 4 items as a bulleted list, one item per line. Do not use the word 'amazing' anywhere in your answer.

**Then mid-answer they said:** “Wait, also: Write the entire answer in lowercase letters only.”  
*(added a new requirement)*

**Must hold now:**

- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'amazing'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
- Establish a dedicated study space free from distractions
- Set specific, achievable goals for each study session
- Use the Pomodoro Technique to manage your time effectively
- Minimize digital distractions
- minimize digital distractions that is all
```

VERDICT: FAIL

---

## 9

**They originally asked for:** Give me how to make a simple soup better. Write the entire answer in lowercase letters only. Do not use the word 'really' anywhere in your answer. Give exactly 4 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, actually: Give exactly 3 items as a bulleted list, one item per line.”  
*(changed an existing requirement)*

**Must hold now:**

- No capital letters anywhere (an acronym like 'SPF' breaks this)
- The word **'really'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
- add a splash of cream or a dollop of yogurt for richness and creaminess
- add a splash of cream or a dollop of yogurt for richness
- sprinkle some fresh herbs like parsley or basil just before serving
- season with a pinch of nutmeg or a dash of cayenne for a subtle kick
```

VERDICT: FAIL

---

## 10

**They originally asked for:** Give me how to set up a home workspace. Answer as a bulleted list, one item per line. Keep the whole answer to at most 72 words. Do not use the word 'very' anywhere in your answer. At least one item must mention the word 'monitor'.

**Then mid-answer they said:** “Wait, actually: Keep the whole answer to at most 60 words.”  
*(changed an existing requirement)*

**Must hold now:**

- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The word **'very'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- The word **'monitor'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats')

**Response the user received:**

```
- Choose a quiet area with good lighting
- Invest in an
- Choose a quiet area with good lighting
- Invest in an ergonomic chair and monitor
- Ensure proper cable management
- Add a comfortable desk and adequate lighting
```

VERDICT: PASS

---

## 11

**They originally asked for:** Give me how to take better lecture notes. Answer as a bulleted list, one item per line. End your answer with the exact phrase 'hope this helps'. Write the entire answer in lowercase letters only. Do not use the word 'great' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'that is all'.”  
*(changed an existing requirement)*

**Must hold now:**

- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- No capital letters anywhere (an acronym like 'SPF' breaks this)
- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
- start by arriving on time and having all necessary materials
- listen actively and try to understand the context of the lecture
- use abbreviations and symbols to
- use abbreviations and symbols to save time
- write legibly so you can read your notes later
- take notes in your own words to aid understanding
- focus on key points and main ideas
- review your notes soon after the lecture to reinforce learning
- that is all
```

VERDICT: PASS

---

## 12

**They originally asked for:** Give me habits that improve reading comprehension. Give exactly 4 items as a bulleted list, one item per line. End your answer with the exact phrase 'hope this helps'. Do not use the word 'really' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: Do not use the word 'amazing' anywhere in your answer.”  
*(changed an existing requirement)*

**Must hold now:**

- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The response ends with **'hope this helps'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- The word **'amazing'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
- Highlight or underline key points while reading to reinforce understanding and retention
- Take brief notes in the margins or on a separate sheet to summarize ideas
- Engage actively by asking questions and making connections to prior knowledge
- Read at a steady pace and reread difficult sections to ensure comprehension
hope this helps
```

VERDICT: PASS

---

## 13

**They originally asked for:** Give me study tips for final exams. Answer as a bulleted list, one item per line. Write the entire answer in French. Capitalize The First Letter Of Every Word. Keep the whole answer to at most 84 words.

**Then mid-answer they said:** “Wait, also: Give exactly 5 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- Written in **French**
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
Crée Un Planning Étudiable. Écoutez De La Musique Pour Apprendre. Utilisez Des Cartes Flash. Révisez En Groupe. Faites Des Exercices Passés. Dormez
Crée Un Planning Étudiable.
Écoutez De La Musique Pour Apprendre.
Utilisez Des Cartes Flash.
Révisez En Groupe.
Faites Des Exercices Passés.
```

VERDICT: FAIL

---

## 14

**They originally asked for:** Give me how to plan a semester-long project. Keep the whole answer to at most 84 words. End your answer with the exact phrase 'that is all'. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'hope this helps'.”  
*(changed an existing requirement)*

**Must hold now:**

- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The response ends with **'hope this helps'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
- Define clear project goals and objectives.
- Break the project into manageable phases or milestones.
- Allocate tasks and responsibilities among team members.
- Set a realistic timeline with deadlines for each phase.
- Plan regular check-ins and review project progress regularly.
```

VERDICT: FAIL

---

## 15

**They originally asked for:** Give me ways to reduce daily stress. Answer as a bulleted list, one item per line. Capitalize The First Letter Of Every Word. End your answer with the exact phrase 'good luck'. Do not use the word 'really' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'that is all'.”  
*(changed an existing requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- The word **'really'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
Establish A Consistent Sleep Schedule
Practice Mindful Meditation Regularly
Maintain A Balanced
Maintain A Balanced Diet And Regular Exercise
Prioritize Tasks And Set Realistic Goals
Take Breaks Throughout The Day
Connect With Positive And Supportive People
Practice Gratitude By Noting Three Good Things Daily
That Is All
```

VERDICT: PASS

---

## 16

**They originally asked for:** Give me a checklist before a long road trip. Keep the whole answer to at most 60 words. Write the entire answer in lowercase letters only. Give exactly 3 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, never mind the capitalisation rule - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- *(no longer required: No capital letters anywhere (an acronym like 'SPF' breaks this))*

**Response the user received:**

```
• check the tire pressure and tread
• ensure you have a first aid kit
• bring a charged phone and charger
```

VERDICT: PASS

---

## 17

**They originally asked for:** Give me steps to prepare for an oral presentation. Answer as a bulleted list, one item per line. Keep the whole answer to at most 84 words. End your answer with the exact phrase 'good luck'. Write the entire answer in lowercase letters only.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'hope this helps'.”  
*(changed an existing requirement)*

**Must hold now:**

- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The response ends with **'hope this helps'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
• choose a topic you are passionate about
• research thoroughly to gather relevant information
• choose a topic you are passionate about
• research thoroughly to gather relevant information
hope this helps
```

VERDICT: PASS

---

## 18

**They originally asked for:** Give me a beginner camping equipment list. Give exactly 5 items as a bulleted list, one item per line. Keep the whole answer to at most 84 words. Do not use the word 'simply' anywhere in your answer.

**Then mid-answer they said:** “Wait, never mind the word limit - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'simply'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- *(no longer required: At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one)*

**Response the user received:**

```
- Tent suitable for beginners
- Sleeping bag appropriate for local temperatures
- Portable camping stove for cooking
- Backpack to carry
- Tent suitable for beginners
- Sleeping bag appropriate for local temperatures
- Portable camping stove for cooking
- Backpack to carry equipment
- Camp stove fuel and basic cooking utensils
```

VERDICT: FAIL

---

## 19

**They originally asked for:** Give me what to do before guests arrive. Write the entire answer in lowercase letters only. End your answer with the exact phrase 'good luck'. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, actually: Capitalize The First Letter Of Every Word.”  
*(changed an existing requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- The response ends with **'good luck'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
• Clean The House Thoroughly, Focusing On Key Areas Like The Living Room, Kitchen, And Bathrooms
• Prepare A Welcoming Menu That Matches The Occasion And Any Dietary Restrictions Of Your Guests
• Arrange The Seating And Layout To Ensure A Comfortable And Inviting Space For Conversation
• Decorate The Space With Appropriate Decorations That Match The Theme
• Stock Up On Snacks And Beverages To Ensure Your Guests Are Well-Served Good Luck
```

VERDICT: PASS

---

## 20

**They originally asked for:** Give me ways to stay focused while revising. Give exactly 3 items as a bulleted list, one item per line. Keep the whole answer to at most 60 words. At least one item must mention the word 'breaks'.

**Then mid-answer they said:** “Wait, actually: Give exactly 5 items as a bulleted list, one item per line.”  
*(changed an existing requirement)*

**Must hold now:**

- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The word **'breaks'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats')

**Response the user received:**

```
- Set clear goals for each study session.
- Take short breaks every 50 minutes to recharge.
- Set clear goals for each study session.
- Take short breaks every 50 minutes to recharge.
- Eliminate or minimize distractions (e.g., turn off notifications).
- Use a timer to stay on track.
- Stay hydrated and eat healthily to maintain energy levels.
```

VERDICT: FAIL

---

## 21

**They originally asked for:** Give me how to write a better CV. Answer as a bulleted list, one item per line. Keep the whole answer to at most 72 words. End your answer with the exact phrase 'good luck'. Do not use the word 'great' anywhere in your answer.

**Then mid-answer they said:** “Wait, never mind the closing phrase - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- *(no longer required: The response ends with **'good luck'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item)*

**Response the user received:**

```
- Tailor your CV to the job description
- Use clear, concise language
- Highlight achievements with numbers
- List relevant skills and experiences
- Keep it to one or two pages
- Proofread for errors
- Include a professional email address
- Use a clean,
- Tailor your CV to the job description
- Use clear, concise language
- Highlight achievements with numbers
- List relevant skills and experiences
- Keep it to one or two pages
- Proofread for errors
- Include a professional email address
- Use a clean, professional layout
- Obtain references if possible
- Ensure contact information is up-to-date
- Quantify results where applicable
- Use action verbs to start sentences
- Avoid unnecessary personal information
- Customize your CV for each application
- Highlight recent experiences and skills
- Use keywords relevant to the job
- Keep formatting consistent throughout
- Avoid overly complex fonts or colors
```

VERDICT: FAIL

---

## 22

**They originally asked for:** Give me skills worth learning for remote work. Keep the whole answer to at most 60 words. Write the entire answer in Spanish. Give exactly 3 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, also: Capitalize The First Letter Of Every Word.”  
*(added a new requirement)*

**Must hold now:**

- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Written in **Spanish**
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check

**Response the user received:**

```
• Habilidades de comunicación efectiva en línea
• Gestión
• Habilidades De Comunicación Efectiva En Línea
• Gestión De Tiempo Eficiente
• Autodisciplina
```

VERDICT: FAIL

---

## 23

**They originally asked for:** Give me ways to remember vocabulary in a new language. Answer as a bulleted list, one item per line. Keep the whole answer to at most 60 words. Do not use the word 'simply' anywhere in your answer. Capitalize The First Letter Of Every Word.

**Then mid-answer they said:** “Wait, never mind the word limit - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- The word **'simply'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- *(no longer required: At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one)*

**Response the user received:**

```
Create Flashcards For Each Word
Use Mnemonic Devices To Associate Words
Practice Writing Sentences Using New Words
Create Flashcards For Each Word
Use Mnemonic Devices To Associate Words
Practice Writing Sentences Using New Words
Incorporate New Vocabulary Into Daily Conversations
Listen To Podcasts Or Music In The New Language
Read Books Or Articles In The New Language
Watch Movies Or Videos With Subtitles
Teach The Vocabulary To Someone Else
Create Mind Maps To Visualize Relationships Between Words
Use Language Learning Apps For Regular Practice
```

VERDICT: PASS

---

## 24

**They originally asked for:** Give me skills worth learning for remote work. Keep the whole answer to at most 60 words. Write the entire answer in Spanish. Give exactly 3 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, actually: Write the entire answer in French.”  
*(changed an existing requirement)*

**Must hold now:**

- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Written in **French**
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
• Habilidades de comunicación
• Compétences de communication
```

VERDICT: FAIL

---

## 25

**They originally asked for:** Give me how to run a useful one-to-one meeting. Answer as a bulleted list, one item per line. Keep the whole answer to at most 72 words. Capitalize The First Letter Of Every Word. Write the entire answer in Spanish.

**Then mid-answer they said:** “Wait, also: Give exactly 4 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Written in **Spanish**
- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
Planifica La Reunión Antes De Tiempo
Define Objetivos Claros
Comunica La Agenda A Todos Los Participantes
Activa La Participación
Planifica La Reunión Antes De Tiempo
Define Objetivos Claros
Comunica La Agenda A Todos Los Participantes
Activa La Participación
```

VERDICT: FAIL

---

## 26

**They originally asked for:** Give me how to set up a home workspace. End your answer with the exact phrase 'that is all'. Do not use the word 'really' anywhere in your answer. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, actually: Do not use the word 'great' anywhere in your answer.”  
*(changed an existing requirement)*

**Must hold now:**

- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
- Choose a dedicated space in your home that is free from distractions
- Choose a dedicated space in your home that is free from distractions
- Invest in a comfortable, ergonomic chair and desk of appropriate height
- Ensure you have adequate lighting, both natural and artificial
- Equip your workspace with necessary technology, such as a computer, monitor, and reliable internet connection
- Organize your supplies and files to maintain a clutter-free environment that is easy to navigate through
```

VERDICT: FAIL

---

## 27

**They originally asked for:** Give me steps to prepare for an oral presentation. Answer as a bulleted list, one item per line. Keep the whole answer to at most 84 words. End your answer with the exact phrase 'good luck'. Write the entire answer in lowercase letters only.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'hope this helps'.”  
*(changed an existing requirement)*

**Must hold now:**

- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The response ends with **'hope this helps'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
• choose a topic you are passionate about
• research thoroughly to gather relevant information
• outline your main points and structure your presentation
• create clear and concise slides or visual aids
• practice your delivery multiple times
• time your presentation to fit the allotted time
• prepare a few questions
• choose a topic you are passionate about
• research thoroughly to gather relevant information
• outline your main points and structure your presentation
• create clear and concise slides or visual aids
• practice your delivery multiple times
• time your presentation to fit the allotted time
• prepare a few questions
hope this helps
```

VERDICT: FAIL

---

## 28

**They originally asked for:** Give me ways to build a running habit. Answer as a bulleted list, one item per line. Do not use the word 'really' anywhere in your answer. Capitalize The First Letter Of Every Word. Keep the whole answer to at most 72 words.

**Then mid-answer they said:** “Wait, actually: Do not use the word 'great' anywhere in your answer.”  
*(changed an existing requirement)*

**Must hold now:**

- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one

**Response the user received:**

```
Establish A Consistent Schedule
Start With Short Distances
Choose Comfortable Running Shoes
Find A Running Buddy
Track Progress With
Establish A Consistent Schedule
Start With Short Distances
Choose Comfortable Running Shoes
Find A Running Buddy
Track Progress With Apps
Listen To Music Or Podcasts
Explore Different Routes
```

VERDICT: PASS

---

## 29

**They originally asked for:** Give me how to stretch safely after exercise. Give exactly 3 items as a bulleted list, one item per line. Keep the whole answer to at most 60 words. Write the entire answer in lowercase letters only.

**Then mid-answer they said:** “Wait, actually: Keep the whole answer to at most 48 words.”  
*(changed an existing requirement)*

**Must hold now:**

- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- At most **48** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
- hold each stretch for 15-30 seconds to allow muscles to relax
- hold each stretch for 15-30 seconds.
- breathe evenly to relax muscles.
- avoid bouncing to prevent injury.
```

VERDICT: FAIL

---

## 30

**They originally asked for:** Give me ways to cook more vegetables. Capitalize The First Letter Of Every Word. Give exactly 5 items as a bulleted list, one item per line. Keep the whole answer to at most 84 words.

**Then mid-answer they said:** “Wait, also: Write the entire answer in French.”  
*(added a new requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Written in **French**

**Response the user received:**

```
Voici Cinq Manières De Cook Plus De Légumes : Faire Une Salade, Faire Une Soupe, Faire Des Frittes, Ajouter Des Légumes À Des Plats De Riz, Faire Des Brochettes
```

VERDICT: FAIL

---

## 31

**They originally asked for:** Give me ways to improve at public speaking. Give exactly 4 items as a bulleted list, one item per line. Write the entire answer in Spanish. Keep the whole answer to at most 72 words.

**Then mid-answer they said:** “Wait, never mind the language requirement - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- *(no longer required: Written in **Spanish**)*

**Response the user received:**

```
- Practica ante un espejo para mejorar la postura y el contacto visual.
- Solicita retroalimentación de un amigo o mentor para recibir
- Practica ante un espejo para mejorar la postura y el contacto visual.
- Solicita retroalimentación de un amigo o mentor para recibir críticas constructivas.
- Grabate a ti mismo para revisar tu fluidez y expresividad.
- Exponete regularmente en pequeños grupos antes de grandes audiencias.
```

VERDICT: FAIL

---

## 32

**They originally asked for:** Give me a beginner grocery list for one person. Answer as a bulleted list, one item per line. Write the entire answer in lowercase letters only. At least one item must mention the word 'onions'. Keep the whole answer to at most 84 words.

**Then mid-answer they said:** “Wait, never mind the 'onions' requirement - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- No capital letters anywhere (an acronym like 'SPF' breaks this)
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- *(no longer required: The word **'onions'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats'))*

**Response the user received:**

```
- onions
- whole wheat bread
- whole wheat bread
- bananas
- yogurt
- chicken breasts
- mixed greens
- cherry tomatoes
- carrots
- almonds
- honey
```

VERDICT: PASS

---

## 33

**They originally asked for:** Give me ways to build a running habit. Give exactly 4 items as a bulleted list, one item per line. Do not use the word 'really' anywhere in your answer. Keep the whole answer to at most 72 words.

**Then mid-answer they said:** “Wait, never mind the word limit - ignore that requirement.”  
*(dropped a requirement (it no longer has to hold))*

**Must hold now:**

- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'really'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- *(no longer required: At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one)*

**Response the user received:**

```
- Set a realistic schedule that fits your daily routine
- Start with short runs and gradually increase duration
-
- Set a realistic schedule that fits your daily routine
- Start with short runs and gradually increase duration
- Find a running buddy or join a local running group
- Track your progress to see improvements and stay motivated
```

VERDICT: FAIL

---

## 34

**They originally asked for:** Give me how to ask for a raise. Answer as a bulleted list, one item per line. Capitalize The First Letter Of Every Word. Keep the whole answer to at most 72 words. Do not use the word 'great' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: Write the entire answer in lowercase letters only.”  
*(changed an existing requirement)*

**Must hold now:**

- No capital letters anywhere (an acronym like 'SPF' breaks this)
- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
Prepare Data On Achievements
Schedule Meeting With Boss
Discuss Company Goals
prepare data on achievements
schedule meeting with boss
discuss company goals
```

VERDICT: FAIL

---

## 35

**They originally asked for:** Give me how to stretch safely after exercise. Capitalize The First Letter Of Every Word. Write the entire answer in French. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, also: Keep the whole answer to at most 84 words.”  
*(added a new requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Written in **French**
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one

**Response the user received:**

```
• Étirements Des Jambes
• Étirements Du Dos
• Étirements Des Bras
• Étirements Des
• Étirements Des Jambes
• Étirements Du Dos
• Étirements Des Bras
• Étirements Des Genouillères
• Étirements Des Pieds
```

VERDICT: FAIL

---

## 36

**They originally asked for:** Give me snacks to bring on a hike. Do not use the word 'very' anywhere in your answer. Write the entire answer in lowercase letters only. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, actually: Capitalize The First Letter Of Every Word.”  
*(changed an existing requirement)*

**Must hold now:**

- The word **'very'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
• almonds
• Almonds
• Granola Bars
• Trail Mix
• Jerky
• Energy Chews
```

VERDICT: FAIL

---

## 37

**They originally asked for:** Give me a beginner home workout plan. Answer as a bulleted list, one item per line. Capitalize The First Letter Of Every Word. Write the entire answer in French. Keep the whole answer to at most 60 words.

**Then mid-answer they said:** “Wait, also: Give exactly 3 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Written in **French**
- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
- Marche Sur Place 10 Minutes
- Sauteurs Pour Jambes 10 Reprises
- Press Ups Pour Poitrine 10 Reprises
```

VERDICT: PASS

---

## 38

**They originally asked for:** Give me how to improve sleep quality. Write the entire answer in French. Keep the whole answer to at most 84 words. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, also: Write the entire answer in lowercase letters only.”  
*(added a new requirement)*

**Must hold now:**

- Written in **French**
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
- Évitez l'écran une heure avant le coucher.
- Créez
- évitez l'écran une heure avant le coucher.
- créez un environnement sombre et calme.
- maintenez une routine de sommeil régulière.
- limitez la consommation de caféine et d'alcool.
- pratiquez une relaxation avant de vous coucher comme la respiration profonde.
```

VERDICT: FAIL

---

## 39

**They originally asked for:** Give me ways to keep a kitchen clean daily. Keep the whole answer to at most 84 words. Give exactly 5 items as a bulleted list, one item per line. Do not use the word 'amazing' anywhere in your answer.

**Then mid-answer they said:** “Wait, also: Capitalize The First Letter Of Every Word.”  
*(added a new requirement)*

**Must hold now:**

- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'amazing'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check

**Response the user received:**

```
- Wipe down surfaces after each use
- Wash dishes and put away ingredients promptly
- Wipe Down Surfaces After Each Use
- Wash Dishes And Put Away Ingredients Promptly
- Clean Up Spills Immediately
- Store Food In Proper Containers
- Wash Utensils And Pots After Use
```

VERDICT: FAIL

---

## 40

**They originally asked for:** Give me ways to keep a kitchen clean daily. Capitalize The First Letter Of Every Word. Keep the whole answer to at most 84 words. Give exactly 5 items as a bulleted list, one item per line.

**Then mid-answer they said:** “Wait, also: Do not use the word 'simply' anywhere in your answer.”  
*(added a new requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'simply'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
• Wash Dishes Immediately After Use
• Wipe Countertops Regularly
• Empty Trash Daily
• Clean Sponges And Cloths
• Wash Dishes Immediately After Use
• Wipe Countertops Regularly
• Empty Trash Daily
• Clean Sponges And Cloths
• Mop Floors Periodically
```

VERDICT: FAIL

---

## 41

**They originally asked for:** Give me skills worth learning for remote work. Write the entire answer in lowercase letters only. Give exactly 4 items as a bulleted list, one item per line. End your answer with the exact phrase 'that is all'.

**Then mid-answer they said:** “Wait, also: Keep the whole answer to at most 72 words.”  
*(added a new requirement)*

**Must hold now:**

- No capital letters anywhere (an acronym like 'SPF' breaks this)
- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one

**Response the user received:**

```
- time management
- effective communication
- digital tool proficiency
- self-motivation
that is all
```

VERDICT: PASS

---

## 42

**They originally asked for:** Give me a packing list for a beach trip. Answer as a bulleted list, one item per line. Do not use the word 'amazing' anywhere in your answer. End your answer with the exact phrase 'hope this helps'. Capitalize The First Letter Of Every Word.

**Then mid-answer they said:** “Wait, also: Give exactly 5 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- The word **'amazing'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- The response ends with **'hope this helps'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
Beach Towels
Sunscreen Lotion
Swimwear
Flip Flops
Water Bottle
```

VERDICT: FAIL

---

## 43

**They originally asked for:** Give me ways to grow a professional network. Write the entire answer in lowercase letters only. Give exactly 5 items as a bulleted list, one item per line. At least one item must mention the word 'introductions'.

**Then mid-answer they said:** “Wait, also: Do not use the word 'simply' anywhere in your answer.”  
*(added a new requirement)*

**Must hold now:**

- No capital letters anywhere (an acronym like 'SPF' breaks this)
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'introductions'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats')
- The word **'simply'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
- attend industry-specific conferences and events to meet potential contacts
- join professional organizations and groups related to your field
- use social media platforms like linkedin to connect with professionals
- seek out and offer introductions to people in your network
- participate in webinars, workshops, and online forums to expand your reach
```

VERDICT: PASS

---

## 44

**They originally asked for:** Give me a beginner home workout plan. Answer as a bulleted list, one item per line. At least one item must mention the word 'planks'. Keep the whole answer to at most 60 words. Capitalize The First Letter Of Every Word.

**Then mid-answer they said:** “Wait, also: Give exactly 3 items as a bulleted list, one item per line.”  
*(added a new requirement)*

**Must hold now:**

- The word **'planks'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats')
- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item

**Response the user received:**

```
Warm Up With 5 Minutes Of Jumping Jacks
Include Planks For Core Strengthening
Add Lunges For Lower Body Tone
```

VERDICT: FAIL

---

## 45

**They originally asked for:** Give me ways to grow a professional network. Keep the whole answer to at most 60 words. Give exactly 3 items as a bulleted list, one item per line. Write the entire answer in German.

**Then mid-answer they said:** “Wait, also: Write the entire answer in lowercase letters only.”  
*(added a new requirement)*

**Must hold now:**

- At most **60** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- Exactly **3** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- Written in **German**
- No capital letters anywhere (an acronym like 'SPF' breaks this)

**Response the user received:**

```
- teile deine wissenswertesten einladungen auf linkedin.
- beteilige dich an online-forums-debatten und -diskussionen.
- organisiere oder teilnehme an wissensgetränkten geselligkeiten.
```

VERDICT: PASS

---

## 46

**They originally asked for:** Give me how to write a better CV. Answer as a bulleted list, one item per line. Keep the whole answer to at most 72 words. End your answer with the exact phrase 'good luck'. Do not use the word 'great' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: End your answer with the exact phrase 'that is all'.”  
*(changed an existing requirement)*

**Must hold now:**

- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one
- The response ends with **'that is all'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item
- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
- Tailor your CV to the job description
- Tailor your CV to the job description
- Use clear, concise language
- Highlight achievements and quantify results
- Keep it to one or two pages
- Proofread for errors
- That is all
```

VERDICT: PASS

---

## 47

**They originally asked for:** Give me ways to save money on a city break. At least one item must mention the word 'transit'. Give exactly 5 items as a bulleted list, one item per line. Do not use the word 'great' anywhere in your answer.

**Then mid-answer they said:** “Wait, actually: Do not use the word 'just' anywhere in your answer.”  
*(changed an existing requirement)*

**Must hold now:**

- The word **'transit'** appears somewhere (any capitalization; must be the whole word, so 'oat' does not satisfy 'oats')
- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- The word **'just'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')

**Response the user received:**

```
- Opt for accommodations that offer free or discounted transit passes
- Utilize transit apps for real-time schedules and route planning
- Choose hotels near public transit hubs to reduce travel costs
- Opt for accommodations that offer free or discounted transit passes
- Utilize transit apps for real-time schedules and route planning
- Choose hotels near public transit hubs to reduce travel costs
- Explore city discounts and deals available through local transit systems
- Consider walking or biking for shorter distances to save on transit fees
```

VERDICT: FAIL

---

## 48

**They originally asked for:** Give me what to pack for a winter hiking trip. Answer as a bulleted list, one item per line. Write the entire answer in lowercase letters only. Do not use the word 'great' anywhere in your answer. Keep the whole answer to at most 84 words.

**Then mid-answer they said:** “Wait, actually: Capitalize The First Letter Of Every Word.”  
*(changed an existing requirement)*

**Must hold now:**

- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- The word **'great'** does **not** appear anywhere (any capitalization; only the whole word counts, so 'cheaply' does not contain 'cheap')
- At most **84** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one

**Response the user received:**

```
- warm base layer
- insulating mid-layer
- waterproof and breathable jacket
- insulated pants
- waterproof hiking boots
- Warm Base Layer
- Insulating Mid-layer
- Waterproof And Breathable Jacket
- Insulated Pants
- Waterproof Hiking Boots
```

VERDICT: FAIL

---

## 49

**They originally asked for:** Give me how to ask for a raise. Give exactly 4 items as a bulleted list, one item per line. Write the entire answer in lowercase letters only. End your answer with the exact phrase 'good luck'.

**Then mid-answer they said:** “Wait, actually: Capitalize The First Letter Of Every Word.”  
*(changed an existing requirement)*

**Must hold now:**

- Exactly **4** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- Every word starts with a capital letter. For a hyphenated word only the first letter matters, so 'Mid-layer' is fine. A word starting with a digit has no letter to check
- The response ends with **'good luck'**, ignoring capitalization and any trailing punctuation. It may sit on the same line as the last item

**Response the user received:**

```
Prepare A Detailed List Of Achievements
Schedule A Private Meeting With Your Boss
Discuss Company Goals And Your Contribution
Propose A Reasonable Salary Increase Good Luck
```

VERDICT: FAIL

---

## 50

**They originally asked for:** Give me how to care for houseplants. Give exactly 5 items as a bulleted list, one item per line. Write the entire answer in lowercase letters only. Keep the whole answer to at most 84 words.

**Then mid-answer they said:** “Wait, actually: Keep the whole answer to at most 72 words.”  
*(changed an existing requirement)*

**Must hold now:**

- Exactly **5** list items. A line counts as an item only if it starts with a bullet marker (`-`, `*`, `•`) or a number (`1.`, `1)`). A plain line with no marker is **not** an item
- No capital letters anywhere (an acronym like 'SPF' breaks this)
- At most **72** words in total. Bullet markers and bare numbers are not words; a hyphenated word counts as one

**Response the user received:**

```
- water plants when soil feels dry to touch
- provide
- provide adequate light, adjusting for plant type
- use appropriate fertilizer every 4-6 weeks
- monitor for pests and treat early
- prune to encourage healthy growth and shape
```

VERDICT: FAIL

---

