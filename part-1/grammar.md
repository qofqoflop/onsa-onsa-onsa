# Phono

a e i o u  
m n  
p t k **q**  
s  
w l j

first syllable: (C)V(n)  
other syllables: CV(n)  
disallowed syllables: ji(n), ti(n), wo(n), wu(n)  
m and n are disallowed after coda n.

# Ortho

same as ipa.

# Grammar

just because the phonology is simple, it doesn’t mean the grammar is simple too.

only suffixes and juxtaposition are allowed. **if juxtaposition requires a consonant between words, use q.**  
the q goes before any vowel-initial word in juxtaposition, including after a word ending in n: unlen \+ ejo \-\> unlenqejo; ila \+ en \+ aponi \-\> ilaqenqaponiki.

so, words can receive from 0 to ? arguments to make their meaning complete.

arguments are specified like: word **e** arg1 **pi** arg2 **pi** arg3 … **on**  
modifiers (adjectives/adverbs) are specified like: word **en** mod1 **pi** mod2 **pi** mod3 … **ki**

**pronouns**  
1st person: **ole**  
2nd person: **osa**  
3rd person: **oqo unkan qinkun koqe ape**  
different pronouns of the same class must refer to different things at a time.  
the 3rd person pronouns work like slots: each one refers to one thing at a time, so using two different ones means referring to two different things. a pronoun can be reassigned to a new referent later.

**greetings**  
noman: hi  
joli: bye

**interesting stuff ig**  
\-tu:  
	makes arguments be specified in reverse order.  
	**example:** noman e ole pi osa on \= I say hi to you.  
	nomantu e osa pi ole on \= same meaning, order reversed (you are greeted by me).  
nu:  
	nu(*x*, …) :: *x*(...)  
	**example:** nu e noman pi ole pi osa on \= noman e ole pi osa on.  
\-san: (causative)  
	(*w* \-san)(*x*, …) : *x* causes *w*(...) to happen  
	**example:** nini e oqo on \= they sleep.  
	ninisan e ole pi oqo on \= I make them sleep.  
\-po:  
	(*w* \-po)(*x*, …) : *x* wants *w*(...) to happen  
	**example:** kikotapo e ole pi osa on \= I want you to jump.  
\-en:  
	(*w* \-en)(*x*, …) : *w*(...) happens in/on/at *x* (i.e. *w* specifies a location/time where *w*(...) happens)  
	**example:** ninien e lokaso pi oqo on \= they sleep at the river.  
	enjaqen e kasote pi enjaqiqi on \= the dog barks at home.

**numbers**  
*see [Numbers](math-and-numbers.md#numbers)*

**\-ino** *versus* **\-sapi**  
think of **\-ino** and **\-sapi** forming words like *scared* and *scary* respectively.

## Edge Cases & Syntax Details

**tense, mood & suffix stacking**  
suffixes attach inside-out (left-to-right function composition):  
*valency/argument-changing* (`-tu`, `-san`, `-po`, `-en`) → *manner* (`-atu` “accidentally”) → *tense* (`-qan` past, `-me` future) → *question* (`-awi`).  
* **example:** ninisantu e oqo pi ole on \= they are made to sleep by me.  
* **example:** kikotaqatuqan e ole on \= I accidentally jumped.  
* **example:** pasatuqanqawi e osa pi oqo on \= were you seen by them?  
(remember: `q` is inserted before any vowel-initial suffix such as `-en`, `-atu`, `-awi`, `-ino`, `-esin`, `-alan`, `-iqi`.)

**questions**  
* **yes/no questions:** attach **\-awi** to the main verb (or end with **onsa**):  
  * pasaqawi e osa pi unpesija on \= do you see the cat? (inserting `q` before vowel-initial `-awi`)  
* **content (wh-) questions:** leave the question word (**qalu** what, **unwe** who, **mela** where, **tamo** when) in situ in the argument slot:  
  * pasa e osa pi qalu on \= what do you see?  
  * ninien e mela pi oqo on \= where do they sleep?

**negation**  
* high-frequency verbs often have dedicated **suppletive negative verbs** (e.g. **pasa** / **anpusi**, **nini** / **lanpuse**, **sona** / **tekijawa**, **lonqa** / **weqona**, **sike** / **mupaso**, **tala** / **qeluni**).  
* other verbs negate by modifying the verb with **ulun** (“not”):  
  * **example:** kikota en ulun ki e ole on \= I don’t jump (contrast suppletive **selunqa e ole on**).  
* on nouns, juxtaposing **\-qulun** forms a **complement noun** (“any member of the category except X”, e.g. **apoqulun** “any food except cheese”, **lomiqulun** “any drink except water”).

**possession (\-esin)**  
attach **\-esin** to the possessor and use it as a modifier inside `en ... ki`:  
* **example:** kasote en oleqesin ki \= my home.  
* **example:** enjaqiqi en waliqesin ki \= the person’s dog.

**coordination**  
use **onwi** (“and”) and **anta** (“or”) between arguments, modifiers, or whole clauses:  
* **example:** sike e ole pi apo onwi pano on \= I eat cheese and bread.  
* **example:** nini e oqo on onwi pasa e ole pi luna on \= they sleep, and I watch the moon.

**nested & relative clauses**  
because every argument list is explicitly bracketed by **e … on** and every modifier list by **en … ki**, clauses nest without ambiguity:  
* **complement clause:** place a full `verb e ... on` clause directly in an argument slot:  
  * sona e ole pi pasa e osa pi unpesija on on \= I know that you see the cat.  
* **relative clause:** place a clause inside `en ... ki`, using the placeholder **min** in the relativized slot:  
  * wali en pasa e ole pi min on ki \= the person whom I see.  
  * lokaso en ninien e min pi oqo on ki \= the river where they sleep.

**conditionals & temporal clauses**  
attach **\-en** (location/time) to the main verb and place the condition/time clause in the first argument slot:  
* **example:** niniqen e kama e losa on pi ole on \= when/if rain comes, I sleep.

**numbers as quantifiers & surnames**  
* **quantifiers:** nouns do not inflect for plural; numbers modify nouns inside `en ... ki` (e.g. `enjaqiqi en iqe ki` \= three dogs).  
* **surnames:** a surname number follows a personal name as a modifier (`nesa en ejo ki`) or is adopted with **jonqesa** (`jonqesa e ole pi ataka on` \= I adopt π as a surname).
