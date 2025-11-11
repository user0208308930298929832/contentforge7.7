
import streamlit as st
import pandas as pd
import random
from datetime import date, time

st.set_page_config(page_title="ContentForge 7.7 • Deluxe", layout="wide")

# ---------------- Session ----------------
ss = st.session_state
if "posts" not in ss: ss.posts = []
if "schedule" not in ss: ss.schedule = []
if "seed" not in ss: ss.seed = 20251111
if "gen_count" not in ss: ss.gen_count = 0
random.seed(ss.seed)

# ---------------- Plans & limits ----------------
PLANS = {
    "Starter": {"price":"9.99 €", "limit": 20, "desc":"20 gerações/mês, export CSV"},
    "Pro":     {"price":"24.99 €", "limit": 10000, "desc":"Geração ilimitada, Planner completo, métricas simuladas"},
    "Prime":   {"price":"49.99 €", "limit": 20000, "desc":"Tudo + Roteiro IA + Agendamento (beta) + API real futura"}
}

# ---------------- Sidebar ----------------
st.sidebar.header("Plano & Perfil")
plan = st.sidebar.selectbox("Plano", list(PLANS.keys()), index=1)
st.sidebar.caption(f"**{plan}** — {PLANS[plan]['price']} / mês · {PLANS[plan]['desc']}")
st.sidebar.progress(min(1.0, ss.gen_count/max(1, PLANS[plan]["limit"])))
st.sidebar.caption(f"Gerações usadas: **{ss.gen_count}/{PLANS[plan]['limit']}**")

st.sidebar.markdown("---")
brand = st.sidebar.text_input("Nome da marca", value=ss.get("brand","Minha Marca"))
niche = st.sidebar.text_input("Nicho/tema", value=ss.get("niche","moda sustentável"))
tone  = st.sidebar.selectbox("Tom", ["profissional","casual","premium","divertido"], index=0)

st.sidebar.markdown("---")
st.sidebar.subheader("📊 Métricas da conta")
with st.sidebar.expander("Ligação automática por link (simulada)"):
    url = st.text_input("URL Instagram/TikTok", placeholder="https://instagram.com/teuperfil")
    if st.button("Atualizar métricas", key="upd_metrics"):
        username = url.strip("/").split("/")[-1] if url else "teuperfil"
        base = sum(ord(c) for c in username) % 5000 + 800
        ss.followers = int(base + random.uniform(0, 5000))
        ss.eng_rate = round(random.uniform(2.2, 6.5), 1)
        ss.reach_avg = int(ss.followers * random.uniform(0.12, 0.45))
        st.success(f"Métricas simuladas para @{username} atualizadas.")

c1,c2,c3 = st.sidebar.columns(3)
c1.metric("Seguidores", value=ss.get("followers", 1500))
c2.metric("Engaj. %", value=ss.get("eng_rate", 3.5))
c3.metric("Alcance", value=ss.get("reach_avg", 1600))

st.title("ContentForge 7.7 • Deluxe")
st.caption("Smart Cards • Hashtags com expandir • Planner completo • Pricing aplicado")

tabs = st.tabs(["✨ Gerar", "📅 Planner", "📈 Performance", "📤 Export"])

# ---------------- Helpers ----------------
PREPS = {"de","da","do","d","a","e","em","para","por"}

def clean_snippet(s: str, max_words: int = 12) -> str:
    if not s: return ""
    w = s.strip().split()
    w = w[:max_words]
    if w and w[-1].lower() in PREPS: w = w[:-1]
    return " ".join(w)

def make_title(platform, brief, niche):
    base = clean_snippet(brief or f"Ideias para {niche}", 12)
    verb = random.choice({"instagram":["Mostra","Apresenta","Revela","Partilha"],
                          "tiktok":["Grava","Mostra","Explica","Desafia"]}.get(platform,["Mostra"]))
    return f"{verb} {base}".capitalize()

def gen_caption(brand, niche, tone, brief):
    tone_hooks = {
        "profissional": ["O essencial funciona sempre.","Clareza antes de volume.","Foco na proposta de valor."],
        "casual": ["Bora tornar isto simples.","Sem rodeios, só o que interessa.","Mais real, menos perfeição."],
        "premium": ["Detalhes que elevam a marca.","Elegância é eliminar o excesso.","Qualidade fala por si."],
        "divertido": ["Isto vai ser divertido 😄","Um toque de humor muda tudo.","Traz energia para o feed!"],
    }
    hook = random.choice(tone_hooks.get(tone, ["Vamos a isto."]))
    core = brief if brief else f"Mostra o lado real de {brand} no nicho de {niche}"
    cta = random.choice([
        "Comenta 🔥 se queres a parte 2!",
        "Marca alguém que precisa disto.",
        "Segue para mais dicas práticas.",
        "Envia mensagem para começarmos hoje."
    ])
    return f"{hook} {core}. {cta}"

def hashtag_miner(niche, brief):
    base = list({*(niche.lower().split()[:3]), *(brief.lower().split()[:4] if brief else [])})
    pool = base + ["tendencias","dicas","howto","looks","rotina","novidades","eco","lifestyle","negocios","pt"]
    random.shuffle(pool)
    tags = [f"#{t}" for t in pool[:15]]
    top3 = tags[:3]
    rest = tags[3:]
    return top3, rest

def score_engine(brief, niche, tone, platform, plan):
    base = 6.0
    if tone=="premium": base += 0.5
    if tone=="divertido": base += random.uniform(0.3,0.6)
    if plan=="Prime": base += 0.6
    elif plan=="Pro": base += 0.3
    if platform=="tiktok":
        vir = base + random.uniform(0.6,1.2)
        fit = base + random.uniform(-0.2,0.4)
    else:
        vir = base + random.uniform(-0.2,0.6)
        fit = base + random.uniform(0.2,0.8)
    basis = (brief or niche)
    diversity = len(set(basis.split())) / (len(basis.split())+1)
    vir += diversity * 1.2
    fit += len(niche.split()) * 0.05
    vir = round(min(10, max(5, vir)),2)
    fit = round(min(10, max(5, fit)),2)
    score = round(vir*0.6 + fit*0.4, 2)
    reach_avg = ss.get("reach_avg",1600)
    eng_rate = ss.get("eng_rate",3.5)
    reach = int(reach_avg * (score/8.0))
    eng = round(max(0.0, eng_rate + (score-7.5)*3.5),1)
    return vir, fit, score, reach, eng

def uniq(prefix, i):
    return f"{prefix}_{i}_{random.randint(1000,9999)}"

# ---------------- Tab: Generate ----------------
with tabs[0]:
    st.subheader("Geração inteligente")
    colA,colB = st.columns([3,2])
    with colA:
        platforms = st.multiselect("Plataformas", ["instagram","tiktok"], default=["instagram","tiktok"])
        brief = st.text_input("O que queres comunicar hoje?", placeholder="Ex.: Lançamento de coleção cápsula…")
        extra  = st.text_area("Informação extra (opcional)", placeholder="Público, oferta, objecção...")
    with colB:
        qty = st.slider("Ideias por plataforma", 1, 10, 4)
        st.info("Dica: escreve um brief claro para variação máxima.")
        if plan=="Starter":
            st.caption("Limite: 20 gerações/mês • Faz upgrade para Pro para ilimitado.")
    generate_clicked = st.button("⚡ Gerar agora", type="primary")

    if generate_clicked:
        if ss.gen_count >= PLANS[plan]["limit"]:
            st.error("Atingiste o limite de gerações do teu plano. Faz upgrade para continuar.")
        else:
            ss.posts = []
            for p in platforms:
                for _ in range(qty):
                    title = make_title(p, brief, niche)
                    caption = gen_caption(brand, niche, tone, brief)
                    top3, rest = hashtag_miner(niche, brief or "")
                    vir, fit, score, reach, eng = score_engine(brief or "", niche, tone, p, plan)
                    ss.posts.append({
                        "platform": p,
                        "title": title,
                        "caption": caption,
                        "top3": top3,
                        "tags_rest": rest,
                        "virality": vir,
                        "brand_fit": fit,
                        "score": score,
                        "reach": reach,
                        "eng": eng
                    })
            for p in platforms:
                subset = [x for x in ss.posts if x["platform"]==p]
                if subset:
                    best = max(subset, key=lambda x: x["score"])
                    best["recommended"] = True
            ss.gen_count += sum(1 for _ in ss.posts)
            st.success("Conteúdo gerado ✅")

    cols = st.columns(2)
    for i,post in enumerate(ss.posts):
        col = cols[i % 2]
        with col:
            with st.container(border=True):
                st.markdown(f"**📱 {post['platform'].capitalize()} — {post['title']}**", help="Título gerado")
                if post.get("recommended"):
                    st.markdown("<div style='display:inline-block; background:#ffd700; color:#111; padding:2px 8px; border-radius:10px; font-weight:600; font-size:0.8rem; margin:4px 0;'>🌟 Nossa recomendação</div>", unsafe_allow_html=True)
                st.write(post["caption"])
                st.caption("Hashtags:  " + " ".join([f"`{t}`" for t in post["top3"]]))
                if post["tags_rest"]:
                    with st.expander(f"Ver todas (+{len(post['tags_rest'])})"):
                        st.code(" ".join(post["top3"] + post["tags_rest"]), language=None)
                k1,k2,k3 = st.columns(3)
                with k1: st.metric("Virality", post["virality"])
                with k2: st.metric("Brand-fit", post["brand_fit"])
                with k3: st.metric("Score", post["score"])
                k4,k5 = st.columns(2)
                with k4: st.caption(f"👀 Alcance: ~{post['reach']:,}".replace(",", "."))
                with k5: st.caption(f"💬 Engaj.: ~{post['eng']}%")
                dkey = uniq("d", i); tkey = uniq("t", i)
                day = st.date_input("Dia", value=date.today(), key=dkey)
                hour = st.time_input("Hora", value=time(18,0), key=tkey)
                if st.button("➕ Adicionar ao Planner", key=uniq("add", i)):
                    ss.schedule.append({
                        "day": day.isoformat(),
                        "time": hour.strftime("%H:%M"),
                        "platform": post["platform"],
                        "title": post["title"],
                        "caption": post["caption"],
                        "hashtags": " ".join(post["top3"] + post["tags_rest"]),
                        "score": post["score"],
                        "eng": post["eng"]
                    })
                    st.success("Adicionado ao Planner.")

# ---------------- Tab: Planner ----------------
with tabs[1]:
    st.subheader("Planner (lista por dia/hora)")
    if not ss.schedule:
        st.info("Sem tarefas ainda. Adiciona a partir da aba **Gerar**.")
    else:
        df = pd.DataFrame(ss.schedule).sort_values(["day","time"]).reset_index(drop=True)
        st.dataframe(df[["day","time","platform","title","score","eng"]], use_container_width=True, hide_index=True)
        st.markdown("### Detalhes")
        for i,row in df.iterrows():
            with st.expander(f"{row['day']} {row['time']} • {row['platform']} — {row['title']}"):
                st.write("**Legenda**")
                st.write(row["caption"])
                st.write("**Hashtags**")
                st.code(row["hashtags"])
                colx, coly = st.columns([1,1])
                with colx:
                    if st.button("Remover", key=uniq("rm", i)):
                        for j,evt in enumerate(ss.schedule):
                            if evt["day"]==row["day"] and evt["time"]==row["time"] and evt["title"]==row["title"]:
                                ss.schedule.pop(j); st.experimental_rerun()

# ---------------- Tab: Performance ----------------
with tabs[2]:
    st.subheader("Performance (estimativas)")
    if not ss.posts:
        st.info("Gera algumas ideias primeiro.")
    else:
        dfp = pd.DataFrame(ss.posts)
        col1,col2,col3 = st.columns(3)
        col1.metric("Score médio", round(dfp["score"].mean(),2))
        col2.metric("Virality média", round(dfp["virality"].mean(),2))
        col3.metric("Brand-fit médio", round(dfp["brand_fit"].mean(),2))
        st.markdown("#### Previsão por post")
        st.dataframe(dfp[["platform","title","score","reach","eng"]], use_container_width=True, hide_index=True)

# ---------------- Tab: Export ----------------
with tabs[3]:
    st.subheader("Exportar CSV")
    posts_df = pd.DataFrame(ss.posts)
    cal_df = pd.DataFrame(ss.schedule)
    cA,cB = st.columns(2)
    with cA:
        if not posts_df.empty:
            st.download_button("⬇️ Posts (CSV)", posts_df.to_csv(index=False).encode("utf-8"),
                               file_name="posts.csv", mime="text/csv")
        else:
            st.info("Sem posts.")
    with cB:
        if not cal_df.empty:
            st.download_button("⬇️ Planner (CSV)", cal_df.to_csv(index=False).encode("utf-8"),
                               file_name="planner.csv", mime="text/csv")
        else:
            st.info("Sem itens no planner.")
