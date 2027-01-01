"""Guide: Free image to video AI.

Imported by scripts/build_site.py. Official image-to-video pages were re-read
on 2026-12-31 (Pacific). This page never names Sora. It links to the
free-generators guide for general free-tier caps and does not copy that table
in full.
"""

PATH = "/guides/free-image-to-video-ai/"
LABEL = "Free image to video"
PHRASE = "Free image to video AI"
QUESTION = "Which tools let you animate a photo for free?"
WATERMARK_Q = "Is there a free image to video AI with no watermark?"
CHECKED = "2027-01-01"  # Eastern date of the re-read below
CHECKED_WHEN = "Jan 1, 2027, 1:23 AM ET (Dec 31, 2026, 10:23 PM PT)"

KREA_I2V = "https://www.krea.ai/apps/image-to-video"
KREA_PLANS = "https://www.krea.ai/pricing"
FLOW_CREATE = "https://support.google.com/flow/answer/16353334?hl=en"
FLOW_START = "https://support.google.com/flow/answer/16353333?hl=en"
FLOW_MODELS = "https://support.google.com/flow/answer/16352836?hl=en"
FLOW_CREDITS = "https://support.google.com/flow/answer/16526234?hl=en"
DREAMINA_I2V = "https://dreamina.capcut.com/ai-video/image-to-video"
DREAMINA_PLANS = "https://dreamina.capcut.com/plans"
DREAMINA_FAQ = "https://dreamina.capcut.com/ai-video/free-image-to-video-generator-credits-faq"
PIKA_PLANS = "https://pika.art/pricing"
WAN_HOME = "https://create.wan.video/"
WAN_PLANS = "https://create.wan.video/pricing?whereToMemberShip=membership_plans"
HAILUO_HOME = "https://hailuoai.video/"
HAILUO_TERMS = "https://hailuoai.video/doc/payment-policy.html"
RUNWAY_PLANS = "https://runway.com/pricing"
KLING_PLANS = "https://kling.ai/app/membership/membership-plan"
HF_PLANS = "https://higgsfield.ai/pricing"
LUMA_PLANS = "https://lumalabs.ai/pricing"
GROK_COM = "https://grok.com/imagine"
XAI_GROK = "https://x.ai/grok"
FIREFLY_I2V = "https://www.adobe.com/products/firefly/features/image-to-video.html"
FIREFLY_PLANS = "https://www.adobe.com/products/firefly/plans.html"
PIX_HOME = "https://pixverse.ai/en"
PIX_PLANS = "https://app.pixverse.ai/subscribe"
VIDU_HOME = "https://www.vidu.com/"
VIDU_PLANS = "https://www.vidu.com/pricing"
AA_I2V = "https://artificialanalysis.ai/video/leaderboard/image-to-video"


def _src(g, url, text="source"):
    e = g["e"]
    href, rel = g["outbound"](url)
    return f'<a href="{e(href)}" rel="{rel}" target="_blank">{e(text)}</a>'


def blurb(g):
    return (
        "Which official free tiers actually let you animate a photo, with the "
        "limits, watermark, and resolution the vendor published."
    )


def description(g):
    text = (
        "Free image to video AI: which tools animate a photo for free, "
        "daily limits, and which official pages say there is no watermark."
    )
    if len(text) > 160:
        raise SystemExit(f"{PATH} meta description is over 160 characters: {len(text)}")
    return text


def render(g):
    e, root, LAST = g["e"], g["root"], g["LAST"]
    dates = [CHECKED, LAST]
    g["SITEMAP_LASTMOD"][PATH] = max(dates)

    def src(url, text="source"):
        return _src(g, url, text)

    krea_i2v = src(KREA_I2V, "Krea’s image-to-video page")
    krea_plans = src(KREA_PLANS, "Krea’s pricing page")
    flow_create = src(FLOW_CREATE, "Create videos in Google Flow")
    flow_start = src(FLOW_START, "Get started with Google Flow")
    flow_models = src(FLOW_MODELS, "Google Flow models and supported features")
    flow_credits = src(FLOW_CREDITS, "Google Flow credit help")
    dreamina_i2v = src(DREAMINA_I2V, "Dreamina’s image-to-video page")
    dreamina_plans = src(DREAMINA_PLANS, "Dreamina plans")
    dreamina_faq = src(DREAMINA_FAQ, "Dreamina’s free-credits FAQ")
    pika_src = src(PIKA_PLANS, "Pika’s pricing page")
    wan_home = src(WAN_HOME, "create.wan.video")
    wan_plans = src(WAN_PLANS, "Wan membership plans")
    hailuo_home = src(HAILUO_HOME, "hailuoai.video")
    hailuo_terms = src(HAILUO_TERMS, "Hailuo payment terms")
    runway_src = src(RUNWAY_PLANS, "Runway’s pricing page")
    kling_src = src(KLING_PLANS, "Kling membership plans")
    hf_src = src(HF_PLANS, "Higgsfield’s pricing page")
    luma_src = src(LUMA_PLANS, "Luma’s pricing page")
    grok_src = src(GROK_COM, "grok.com/imagine")
    xai_src = src(XAI_GROK, "x.ai/grok")
    firefly_i2v = src(FIREFLY_I2V, "Adobe Firefly image-to-video")
    firefly_plans = src(FIREFLY_PLANS, "Adobe Firefly plans")
    pix_home = src(PIX_HOME, "PixVerse homepage")
    pix_plans = src(PIX_PLANS, "PixVerse plans")
    vidu_home = src(VIDU_HOME, "Vidu homepage")
    vidu_plans = src(VIDU_PLANS, "Vidu plans")
    aa_i2v = src(AA_I2V, "Artificial Analysis AA-Video-I2V v2.1")

    free_href = root("/guides/free-ai-video-generators/")
    seedance_href = root("/models/seedance-2-5/")
    veo_href = root("/models/veo-3-1/")
    hailuo_href = root("/models/minimax-hailuo/")
    wan_href = root("/models/wan-3-0/")
    kling_href = root("/models/kling-3-0/")
    grok_model = root("/models/grok-imagine/")
    omni_href = root("/models/gemini-omni-flash/")
    flow_calc = root("/guides/google-flow-credits-calculator/")

    def row(tool, i2v, limits, allowance, res, mark, source_html):
        return (
            "<tr>"
            f"<td>{tool}</td>"
            f"<td>{i2v}</td>"
            f"<td>{limits}</td>"
            f"<td>{allowance}</td>"
            f"<td>{res}</td>"
            f"<td>{mark}</td>"
            f"<td>{source_html}</td>"
            "</tr>"
        )

    table = f"""<div class="tblwrap" id="free-i2v-table">
<table style="min-width:1280px;width:1280px">
<thead><tr>
<th>Tool</th>
<th>Image-to-video on the free tier?</th>
<th>Published free-tier limits</th>
<th>Free allowance in clips or seconds (arithmetic)</th>
<th>Resolution</th>
<th>Watermark</th>
<th>Source</th>
</tr></thead>
<tbody>
{row(
    "Krea",
    "Yes, with a free account. The image-to-video page says generating needs a free Krea account.",
    "Free-plan models: MiniMax H3 (up to 15s, start and end frame), Hailuo 2.3 Fast (up to 10s, start frame), and LTX-2 19B (up to 10s, start frame). A free account’s 100 daily compute units cover about two 5-second LTX-2 19B clips at 512p; one Hailuo 2.3 Fast or MiniMax H3 clip costs more than that. MiniMax H3 is on the free plan only during the current MiniMax promotion. Seedance 2.5, Veo 3.1, Wan 3.0, and Kling 3.0 / 4.0 are marked paid-plan.",
    "About two 5-second LTX-2 19B clips at 512p a day, which is about 10 seconds. That figure is Krea’s own example, not a separate clip cap.",
    "Hailuo 2.3 Fast: up to 1080p. LTX-2 19B: 512p or 768p, with the worked free example at 512p. MiniMax H3: resolution not stated on that row.",
    "No visible watermark. Krea’s FAQ says: “No. Krea doesn't add a visible watermark to the videos you generate. Some model providers embed invisible provenance markers, such as Google's SynthID in Veo videos.”",
    f"{krea_i2v} · {krea_plans}, opened {e(CHECKED_WHEN)}. No credit card is required on the $0 plan.",
)}
{row(
    "Google Flow (Veo 3.1 Lite, Omni Flash 1.2)",
    "Yes. Official help says you can animate images and add start and end frames or ingredients to a video prompt.",
    "50 Flow credits a day with or without a paid Google AI plan. Veo 3.1 Lite: all users can generate 4s, 6s, or 8s videos in 720p, at 10 credits per generation for users who are not on Google AI Ultra. Omni Flash 1.2: all users can generate or edit videos up to 10s, at 1 credit per second at 360p or 3 credits per second at 720p. Without a subscription, you may not be able to generate videos during peak hours, roughly 2 PM to 5 PM UTC. A Google account is required.",
    "Arithmetic from those credit costs: 50 daily credits buy five Veo 3.1 Lite clips, which is 20, 30, or 40 seconds depending on the 4s, 6s, or 8s length. The same 50 credits buy about 50 seconds of Omni Flash 1.2 at 360p, or about 16 seconds at 720p.",
    "Veo 3.1 Lite: 720p for all users. Omni Flash 1.2: 360p and 720p for all users.",
    "Not a flat yes or no. Help says Veo and Omni outputs include an invisible SynthID watermark. A visible watermark can be turned on or off, and is applied automatically for users in India, South Korea, and Vietnam who are not on the Google One AI Ultra 20x Plan.",
    f"{flow_create} · {flow_start} · {flow_models} · {flow_credits}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Adobe Firefly",
    "Yes. Adobe’s image-to-video page says you can use the tool for free with an Adobe account, and that a free account gets free daily generations to animate still images into short video clips using the Adobe Firefly Video Model.",
    "Firefly Free lists limited free daily generations for images and video. The free plan does not publish a credit count or a daily clip count. Paid Standard is 2,000 monthly credits, described as up to 20 five-second videos; that figure is for the paid plan.",
    "Not stated. Adobe does not publish how many free daily generations the free plan includes, so a clip or second count cannot be computed.",
    "The image-to-video page says you can select resolution up to 4K, and that resolution settings vary by AI model. A free-tier resolution cap is not stated.",
    "No. Adobe’s FAQ says: “No. Adobe Firefly does not add a watermark to any videos you generate, whether you use the Adobe Firefly Video Model or a partner model, so you’re free to export, download, and share your clips without extra branding.”",
    f"{firefly_i2v} · {firefly_plans}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "PixVerse",
    "Yes. The homepage lists Text &amp; Image to Video and says a free account receives sign-up credits and daily free credits.",
    "Basic is $0, with 60 initial credits and 30 daily credits. Daily credits reset daily. The homepage says Basic video output is limited to 540p and includes a PixVerse watermark. The Basic plan lists PixVerse V6.",
    "Not stated. PixVerse does not publish how many credits one image-to-video clip uses, so 30 daily credits cannot be turned into a clip or second count.",
    "Up to 540p on Basic.",
    "Yes. The homepage says Basic video output includes a PixVerse watermark. Watermark-free output is listed on paid plans.",
    f"{pix_home} · {pix_plans}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Dreamina",
    "Yes. Dreamina’s free-credits FAQ says Dreamina provides a dedicated AI image-to-video generator, and that free users currently receive 120 credits per day.",
    "120 credits a day. The FAQ says there is no fixed number of clips, because the cost depends on the model, duration, resolution, and mode. Seedance 2.5 is described as supporting 4–30 second standard generation; that is a model capability, not a confirmed free-tier allowance.",
    "Not stated. The FAQ says there is no fixed number of clips for 120 credits.",
    "Not stated on the free tier.",
    "Not stated. The plans page and the free-credits FAQ read on this check do not say whether a free download has a watermark.",
    f"{dreamina_i2v} · {dreamina_plans} · {dreamina_faq}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Vidu",
    "Yes as a product. Vidu’s homepage says it supports Image to Video, and that all users receive a set amount of free credits to generate videos at no cost. The free-credit amount is not stated.",
    "The Free plan is $0. The pricing page says new users receive trial credits on sign-up, and that daily login earns credits, without publishing the amounts. Free lists 10 references a month and Q4 model usage at 540P for 2 credits a second.",
    "Not stated. The free-credit amount is not published, so a clip or second count cannot be computed. The 540P rate of 2 credits a second is a model rate, not a free allowance.",
    "The free plan lists 540P for that Q4 model usage. Whether that is the free-tier cap for every model is not stated.",
    "Not stated for the Free plan. Download without watermark is listed as a paid-plan benefit.",
    f"{vidu_home} · {vidu_plans}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Pika",
    "Not a free clip allotment. The Free plan includes all models and no watermark, with 0 monthly credits. Credit packs are available.",
    "0 monthly credits on Free, so you need a pack or some other credit grant to generate.",
    "0 clips from the Free plan’s monthly credits. Arithmetic: 0 monthly credits cannot buy a clip.",
    "Not stated on Free.",
    "No. The pricing page lists No watermark as included on Free.",
    f"{pika_src}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Wan",
    "The product UI lists First &amp; Last Frame and an Image input, and the Free plan is $0. That is not a complete published free image-to-video spec.",
    "Not stated. The Free plan lists $0 and submitting up to 1 video concurrently. It does not publish a credit amount or an image-to-video clip cap.",
    "Not stated.",
    "The homepage control showed 720P in this check. Whether that is a free-tier cap is not stated.",
    "Not stated on the Free plan. Watermark-free download is listed on Pro and Premium.",
    f"{wan_home} · {wan_plans}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Hailuo (MiniMax)",
    "Not stated as a labeled free image-to-video allotment. The homepage has a create box with Omni Reference, and the terms describe free users who can generate and download videos.",
    "Not stated as an amount. Terms say new users who register on or after June 18, 2025 receive a one-time welcome package of free credits that expire three days after being granted. There are no recurring monthly credits stated for free users.",
    "Not stated. The welcome-package size is not published.",
    "The homepage control showed 2K and 5s in this check. Whether that is a free-tier cap is not stated.",
    "Yes. The terms say free users download videos that include a watermark.",
    f"{hailuo_terms} · {hailuo_home}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Kling",
    "Not stated as a free image-to-video allotment. Basic is $0. Monthly credits on Basic are shown as a dash. Daily free credits are listed for subscribers.",
    "Not stated. Basic does not include monthly credits. The comparison lists brand watermark removal as not included on Basic.",
    "Not stated.",
    "1080p/4K video generation is listed as not included on Basic. A free-tier resolution is otherwise not stated.",
    "Yes, on the comparison: brand watermark removal is not included on Basic.",
    f"{kling_src}, opened {e(CHECKED_WHEN)}.",
)}
{row(
    "Runway, Higgsfield, Grok Imagine, Luma",
    f"Not stated as a published free image-to-video path, except Luma, which lists no public free plan. Runway Free is 125 one-time credits for “a selection of generative creative models,” without naming image-to-video. Higgsfield lists a Free plan with limited use ({hf_src}). x.ai/grok lists a Free plan with limited AI usage; making AI images and videos is listed under Premium. grok.com/imagine did not publish a free image-to-video allowance in this check.",
    "Not stated, or no public free plan (Luma).",
    "Not stated. Runway’s Free plan does not say the 125 credits can be spent on image-to-video, so a second count is not computed.",
    "Not stated.",
    "Not stated for these free tiers. Runway lists No watermarks on Standard, not on Free.",
    f"{runway_src} · {hf_src} · {luma_src} · {kling_src} · {grok_src} · {xai_src}, opened {e(CHECKED_WHEN)}.",
)}
</tbody>
</table>
</div>"""

    direct = (
        "Krea, Google Flow, Adobe Firefly, PixVerse, Dreamina, and Vidu publish a free way to animate a photo. "
        "Krea gives 100 compute units a day, about two 5-second clips; Flow gives 50 credits a day; "
        "PixVerse gives 30 daily credits plus 60 sign-up credits; Dreamina says free users get 120 credits a day; "
        "Firefly gives limited free daily generations, with no count published; Vidu says all users get free credits, with no amount published. "
        "Krea says it adds no visible watermark, Firefly says it adds no watermark, and Pika Free has no watermark but 0 monthly credits. "
        "PixVerse and Hailuo say free downloads include a watermark."
    )
    watermark_answer = (
        "Yes, on some tools. Krea says it does not add a visible watermark. Adobe Firefly says it does not add a watermark to any videos you generate. "
        "Pika Free includes no watermark, but that plan has 0 monthly credits. "
        "PixVerse says Basic output includes a PixVerse watermark. Hailuo’s terms say free downloads include a watermark. "
        "Kling’s comparison lists brand watermark removal as not included on Basic. "
        "Google Flow always adds an invisible SynthID watermark; a visible watermark is optional, except that it is applied automatically in India, South Korea, and Vietnam for users who are not on the Google One AI Ultra 20x Plan. "
        "Dreamina, Vidu, Wan, Runway Free, Higgsfield, Grok Imagine, and Luma: not stated on the pages read for a free image-to-video download."
    )
    a_q = (
        "The clearest published free image-to-video paths, as of Jan 1, 2027, are Krea’s free account, "
        "Google Flow’s 50 daily credits, Adobe Firefly’s free daily generations, PixVerse Basic, "
        "and Dreamina’s 120 free credits a day. Krea’s free units cover about two 5-second LTX-2 19B clips at 512p. "
        "Flow’s 50 credits buy five Veo 3.1 Lite clips, by the credit cost on Google’s help page. "
        "Dreamina and Vidu publish a free credit grant without a fixed clip count. "
        "Pika Free has no watermark and 0 monthly credits. For the wider free-tier caps, watermarks, and paid steps, "
        "use the free AI video generators guide rather than this page."
    )
    a_how = (
        "Image-to-video AI takes a still photo as the starting picture and "
        "generates the frames that follow, usually with a short motion prompt. "
        "This guide only lists a tool when an official page says, or clearly "
        "shows, that you can start from an image on a free tier. Quality "
        "leaderboards such as Artificial Analysis’s image-to-video board are "
        "useful for paid-model comparisons; they are not a free-tier allotment."
    )
    a_best = (
        "If you want a documented free photo-to-video path with no card and no visible watermark: Krea Free. "
        "If you want a vendor statement of no watermark at all: Adobe Firefly, with limited free daily generations and no published count. "
        "If you already have a Google account: Google Flow, at 50 credits a day. "
        "If you want Seedance image-to-video in a consumer app: Dreamina says free users get 120 credits a day, with no fixed number of clips. "
        "If you only care about a watermark-free $0 plan, Pika Free has no watermark and 0 monthly credits, so it is not by itself a source of free clips."
    )
    a_unknown = (
        "Not stated, and not guessed: Firefly’s free daily generation count; PixVerse’s credits per clip; "
        "Dreamina’s free resolution cap and free watermark; Vidu’s free-credit amount and free watermark; "
        "Wan’s free credit amount; Hailuo’s welcome-package size; Kling’s free image-to-video clip cap; "
        "Runway Free image-to-video; Higgsfield’s free clip cap; Grok Imagine’s free image-to-video allowance; "
        "and Luma, which has no public free plan. Viggle’s official pages describe putting a photo into an existing clip, "
        "not a free image-to-video allowance, so Viggle is not a row on this page."
    )

    faqs = [
        (QUESTION, a_q),
        (WATERMARK_Q, watermark_answer),
        ("How does free image-to-video AI work, and what does this page cover?", a_how),
        ("Which free image-to-video option is best for each use?", a_best),
        ("What is confirmed, and what is not?", a_unknown),
    ]
    for q, a in faqs:
        raw = (q + " " + a).lower()
        for bad in ("subscribe", "newsletter", "buttondown"):
            if bad in raw:
                raise SystemExit(f"{PATH} FAQ text contains {bad}")

    lead = (
        f"Animating a photo is different from a text-only free tier. This guide "
        f"covers which official tools offer image-to-video on a free tier, and "
        f"the limits, watermark, and resolution those pages actually publish. "
        f"Official pages were re-read {e(CHECKED_WHEN)}. It does not repeat the "
        f"full free-tier table; for credits, catch-alls, and paid steps see "
        f"<a href=\"{e(free_href)}\">free AI video generators: what you get</a>."
    )

    takeaways = """<div class="card" id="takeaways">
<h2>Key takeaways</h2>
<ul>
<li><b>Krea Free is a documented path, and Krea says there is no visible watermark.</b> A free account, no credit card, 100 compute units a day, about two 5-second LTX-2 19B clips at 512p.</li>
<li><b>Adobe Firefly says it adds no watermark.</b> A free Adobe account gets limited free daily generations. The free plan does not publish the count.</li>
<li><b>Google Flow, 50 credits a day.</b> Official help says you can animate images. Arithmetic from the published credit costs: five Veo 3.1 Lite clips, or about 50 seconds of Omni Flash 1.2 at 360p.</li>
<li><b>PixVerse Basic has a watermark.</b> 60 sign-up credits and 30 daily credits, video up to 540p.</li>
<li><b>Dreamina: 120 free credits a day.</b> No fixed number of clips. The free watermark is not stated on the pages read.</li>
<li><b>Pika Free is not a source of free clips.</b> No watermark, but 0 monthly credits.</li>
</ul>
</div>"""

    body = f"""<p class="small"><a href="{root("/guides/")}">Guides</a> › Free image to video</p>
<h1>{e(PHRASE)}</h1>
<p class="lead">{lead}</p>
<p>{e(direct)}</p>
<p class="small">Last checked {e(LAST)}. Last updated {e(CHECKED)}. Official pages were re-read {e(CHECKED_WHEN)}. Affiliate links never change this price order.</p>
{takeaways}

<h2>{e(QUESTION)}</h2>
<p>{e(a_q)}</p>

<h2>{e(WATERMARK_Q)}</h2>
<p>{e(watermark_answer)}</p>
<ul>
<li><b>Krea:</b> No visible watermark. {krea_i2v}.</li>
<li><b>Adobe Firefly:</b> No watermark. {firefly_i2v}.</li>
<li><b>Pika Free:</b> No watermark, and 0 monthly credits. {pika_src}.</li>
<li><b>Google Flow:</b> Invisible SynthID on Veo and Omni. Visible watermark is optional, and automatic in India, South Korea, and Vietnam unless the account is on Google One AI Ultra 20x. {flow_start}.</li>
<li><b>PixVerse Basic:</b> Yes, a PixVerse watermark. {pix_home}.</li>
<li><b>Hailuo free downloads:</b> Yes. {hailuo_terms}.</li>
<li><b>Kling Basic:</b> Yes, because brand watermark removal is not included. {kling_src}.</li>
<li><b>Dreamina, Vidu, Wan, Runway Free, Higgsfield, Grok Imagine:</b> not stated.</li>
</ul>

<h2>How does free image-to-video AI work, and what does this page cover?</h2>
<p>{e(a_how)} {aa_i2v} is a public quality source if you want paid-model Elo; this page does not invent scores and does not rank free tiers by Elo.</p>

<h2>Free image-to-video tools, limits, watermark, and resolution</h2>
<p>One row per tool. A “yes” means an official page published a free way to start from an image. The clips-or-seconds column is arithmetic from the vendor’s own credit and length figures, and only where those figures are enough to compute it. Anything those pages do not state is marked not stated.</p>
{table}

<h2>Which free image-to-video option is best for each use?</h2>
<p>{e(a_best)}</p>
<ul>
<li><b>A documented free photo-to-video path, no card, no visible watermark.</b> Krea Free. {krea_i2v} · {krea_plans}. Related: <a href="{e(hailuo_href)}">MiniMax Hailuo model page</a>.</li>
<li><b>No watermark, limited free daily generations.</b> Adobe Firefly. {firefly_i2v} · {firefly_plans}.</li>
<li><b>Official frames-to-video on a daily credit grant.</b> Google Flow, with a Google account and 50 daily credits. Related: <a href="{e(flow_calc)}">Google Flow credits calculator</a> · <a href="{e(veo_href)}">Veo 3.1</a> · <a href="{e(omni_href)}">Gemini Omni Flash</a>.</li>
<li><b>Seedance in a consumer app.</b> Dreamina’s image-to-video page, with 120 free credits a day per its FAQ. {dreamina_i2v} · {dreamina_faq} · {dreamina_plans}. <a href="{e(seedance_href)}">Seedance 2.5 model page</a>.</li>
<li><b>If you only wanted a watermark-free $0 plan.</b> Pika Free has no watermark and 0 monthly credits, so it is not a published free clip allotment. {pika_src}.</li>
</ul>
<p>Related: <a href="{e(free_href)}">free AI video generators: what you get</a> · <a href="{e(root("/guides/free-ai-video-generator-no-sign-up/"))}">free AI video generators, no sign-up</a> · <a href="{e(wan_href)}">Wan 3.0 model page</a> · <a href="{e(kling_href)}">Kling 3.0 model page</a> · <a href="{e(grok_model)}">Grok Imagine model page</a>.</p>

<h2>What is confirmed, and what is not?</h2>
<p>{e(a_unknown)}</p>
<p><b>Confirmed on official pages, at the dates in each row:</b> Krea’s free-plan models, unit example, and no-visible-watermark answer; Flow’s frames help, credit costs, and watermark rules; Firefly’s free image-to-video and no-watermark answer; PixVerse Basic credits, 540p, and watermark; Dreamina’s 120-credit daily figure; Vidu’s image-to-video product and unstated free-credit amount; Pika Free’s no-watermark / 0-credit plan; Hailuo’s free watermark; Kling Basic’s missing watermark removal; Luma’s lack of a public free plan. <b>Not stated:</b> the items listed above.</p>
<p class="small">Affiliate links never change this price order.</p>
{g["how_block"]()}
"""

    if "sora" in body.lower() or "sora" in description(g).lower() or "sora" in PHRASE.lower():
        raise SystemExit(f"{PATH} source would name Sora")

    title = g["page_title"](PHRASE)
    desc = description(g)
    g["guide_page"](PATH, title, desc, body, faqs)
    return PATH
