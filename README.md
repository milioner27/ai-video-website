# Jano ki Free AI Video Website — GitHub + Hugging Face

Laptop par kuch install nahi karna. Teen hisay hain:

| Hisah | Kahan chalega | Kaam |
|---|---|---|
| Website (`index.html`) | GitHub Pages (free) | Prompt box aur Generate button |
| Video model (`hf-space/`) | Hugging Face ZeroGPU (free) | Asal video banana |
| Code edit karna | GitHub Codespaces ya github.com editor | Laptop kamzor ho to bhi chalega |

GitHub par video **nahi** ban sakti, kyun ke free GitHub par GPU nahi milta.
Is liye website GitHub par hai aur model Hugging Face par.

## Step 1 — Website GitHub par lagao
1. github.com par naya **public** repository banao, naam masalan `ai-video-website`.
2. `index.html` aur ye `README.md` upload karo (Add file → Upload files).
3. Repository ki **Settings → Pages** mein jao.
4. Source: **Deploy from a branch**, Branch: `main`, folder: `/ (root)`. Save karo.
5. Kuch minute mein website is tarah ke link par live hogi:
   `https://tumhara-username.github.io/ai-video-website/`

## Step 2 — Model Hugging Face par lagao
1. huggingface.co par free account banao.
2. **New Space** banao: SDK **Gradio**, Hardware **ZeroGPU** (paid GPU mat select karna).
3. `hf-space/` folder ki teen files Space mein upload karo:
   `app.py`, `requirements.txt`, `README.md`.
4. Pehli build mein model download hoga, is mein time lagega. Logs mein error aye
   to screenshot le lo.
5. Space ka URL is tarah ka hoga: `https://tumhara-username-space-name.hf.space`

## Step 3 — Dono ko joro
Apni GitHub wali website kholo, upar wale box mein Space ka URL paste karo,
prompt likho aur Generate dabao.

Jab sab theek chal jaye to `index.html` mein `DEFAULT_SPACE_URL` mein apna
Space URL likh do, phir visitors ko URL paste nahi karna parega.

## Limits (sach wali baat)
- **Zero budget hai to kahin card mat lagana.** GitHub Pages public repository
  par free hai aur `username.github.io` wala link bhi free milta hai, domain
  khareedna zaroori nahi. Hugging Face par sirf **ZeroGPU** select karna,
  paid GPU ya PRO kabhi select mat karna. Jahan card mange, wahan ruk jao.
- Ek zaroori baat: apna ZeroGPU Space host karne ke liye free Hugging Face
  account ka email verified aur account **30 din se purana** hona chahiye.
  Is liye account aaj hi bana kar email verify kar lo taake 30 din ginna shuru
  ho jayen. Tab tak website kisi maujooda public Wan Space se connect kar ke
  istemal kar sakte ho, phir apna Space banne par sirf URL badal dena hai.
- Free Hugging Face account ko roz takreeban **5 minute GPU time** milta hai,
  yani roz kuch hi choti videos. Quota khatam ho to aglay din phir milega.
- Video ek clip mein ziada se ziada **5 second** banti hai, lekin website
  mein **8 second (5+3) aur 10 second (5+5)** ka option hai: pehle clip ke
  last frame se dusra clip banta hai aur dono khud jud jatay hain. Tumhein
  kuch extra nahi karna, bas Length mein 8 ya 10 select karo.
  10 second wali video roz ka free quota ziada khayegi, is liye roz sirf
  **1–2 aisi videos** banengi. Jod wali jagah par scene thora change ho
  sakta hai. Quality Google Flow / Veo jaisi nahi hogi,
  aur bolne wali lip-sync is model mein nahi hai.
- Pehli video slow hogi kyun ke model load hota hai.

## Code change karna ho to
Repository mein file kholo aur pencil icon se edit karo, ya
**Code → Codespaces → Create codespace** se browser mein hi pura editor khul
jayega. Laptop par kuch install nahi hoga.
