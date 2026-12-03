const publishedArticles = [
  {"url": "/publications/history/hospodarstvo-ukrainskykh-zemel-xix-stolittia/", "title": "Як змінювалося господарство українських земель у першій половині ХІХ століття", "description": "Кріпацтво, ярмарки, чумацтво й перші фабрики: як жили та працювали люди на українських землях наприкінці XVIII — у першій половині ХІХ століття.", "image": "/images/history/hospodarstvo.webp", "tags": ["istoriia-ukrainy", "xix-stolittia", "hospodarstvo"], "section": "history", "publishedAt": "2026-12-03"},
  {"url": "/publications/history/ukrainske-natsionalne-vidrodzhennia/", "title": "Як почалося українське національне відродження в Наддніпрянщині", "description": "Від «Енеїди» Котляревського до Кирило-Мефодіївського братства: як мова, література й дослідження минулого формували українську самосвідомість.", "image": "/images/history/vidrodzhennia.webp", "tags": ["istoriia-ukrainy", "xix-stolittia", "natsionalni-rukhy"], "section": "history", "publishedAt": "2026-12-03"},
  {"url": "/publications/history/zakhidnoukrainski-zemli-xix-stolittia/", "title": "Як жили селяни й розвивалося господарство західноукраїнських земель", "description": "Галичина, Буковина й Закарпаття у першій половині ХІХ століття: панщина, ремесла, торгівля та реформи Габсбургів у повсякденному житті.", "image": "/images/history/zakhid.webp", "tags": ["istoriia-ukrainy", "xix-stolittia", "hospodarstvo"], "section": "history", "publishedAt": "2026-12-03"},
  {"url": "/publications/history/polske-povstannia-i-dekabrysty-v-ukraini/", "title": "Польське повстання й декабристи: які рухи діяли на українських землях", "description": "Як польське повстання 1830–1831 років і російський опозиційний рух вплинули на Правобережжя та Наддніпрянщину — і чому їхні цілі не були однаковими.", "image": "/images/history/rukhy.webp", "tags": ["istoriia-ukrainy", "xix-stolittia", "natsionalni-rukhy"], "section": "history", "publishedAt": "2026-12-03"},

  {
    url: "/daily/yak-zberigaty-ovochi/",
    title: "Як зберігати овочі, щоб вони довше залишалися свіжими",
    description: "Кілька простих правил для зберігання овочів: волога, пакування та продукти, яким краще лежати окремо.",
    image: "🥕",
    tags: ["zberigannya-produktiv", "ovochi", "pobut"]
  },
  {"url":"/daily/yak-zberigaty-hlib/","title":"Як зберігати хліб, щоб він довше залишався свіжим","description":"Поради щодо зберігання хліба: як обрати пакування, де тримати буханець і коли доречне заморожування.","image":"🍞","tags":["zberigannya-produktiv","pobut"]},
  {"url":"/daily/yak-prybraty-zapah-z-holodylnyka/","title":"Як прибрати неприємний запах із холодильника","description":"Як знайти джерело запаху в холодильнику, очистити полиці та запобігти його повторній появі.","image":"🧊","tags":["zberigannya-produktiv","pobut"]},
  {"url":"/daily/yak-vyvesty-plyamu-vid-kavy/","title":"Як вивести свіжу пляму від кави з одягу","description":"Що зробити зі свіжою плямою від кави: промокнути тканину, промити водою та випрати за рекомендаціями на етикетці.","image":"☕","tags":["pobut"]}
];

function articleCard(article) {
  const card = document.createElement("article");
  card.className = "article-card";

  const image = document.createElement("a");
  image.className = "card-image placeholder-image produce";
  image.href = article.url;
  image.setAttribute("aria-label", `Відкрити публікацію: ${article.title}`);
  if (article.image.startsWith("/")) {
    const picture = document.createElement("img");
    picture.src = article.image;
    picture.alt = "";
    picture.loading = "lazy";
    picture.width = 1672;
    picture.height = 941;
    image.append(picture);
  } else {
    const imageContent = document.createElement("span");
    imageContent.setAttribute("aria-hidden", "true");
    imageContent.textContent = article.image;
    image.append(imageContent);
  }

  const copy = document.createElement("div");
  copy.className = "card-copy";
  const heading = document.createElement("h2");
  const title = document.createElement("a");
  title.href = article.url;
  title.textContent = article.title;
  heading.append(title);
  const description = document.createElement("p");
  description.textContent = article.description;
  copy.append(heading, description);

  card.append(image, copy);
  return card;
}

function renderCards(container, articles) {
  container.replaceChildren(...articles.map(articleCard));
}

document.addEventListener("DOMContentLoaded", () => {
  const latest = document.querySelector("#latest-publications");
  if (latest) {\n    const newestFirst = publishedArticles\n      .map((article, index) => ({ article, index }))\n      .sort((a, b) => (b.article.publishedAt || "").localeCompare(a.article.publishedAt || "") || b.index - a.index)\n      .map(item => item.article);\n    renderCards(latest, newestFirst);\n  }

  const daily = document.querySelector("#daily-publications");
  if (daily) renderCards(daily, publishedArticles.filter(article => !article.section).reverse());

  const tagPage = document.querySelector("[data-tag]");
  if (tagPage) {
    const articles = publishedArticles.filter(article => article.tags.includes(tagPage.dataset.tag));
    renderCards(tagPage, articles);
  }

  const recommendations = document.querySelector("[data-recommendations]");
  if (recommendations) {
    const current = publishedArticles.find(article => article.url === window.location.pathname);
    if (!current) return;

    const candidates = publishedArticles
      .filter(article => article.url !== current.url && Boolean(article.section) === Boolean(current.section))
      .map(article => ({
        article,
        commonTags: article.tags.filter(tag => current.tags.includes(tag)).length,
        random: Math.random()
      }))
      .sort((a, b) => b.commonTags - a.commonTags || a.random - b.random)
      .slice(0, 3)
      .map(candidate => candidate.article);

    const section = recommendations.closest(".recommendations");
    section.hidden = candidates.length === 0;
    renderCards(recommendations, candidates);
  }
});
