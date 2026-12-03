const publishedArticles = [
  {
    url: "/daily/yak-zberigaty-ovochi/",
    title: "Як зберігати овочі, щоб вони довше залишалися свіжими",
    description: "Кілька простих правил для зберігання овочів: волога, пакування та продукти, яким краще лежати окремо.",
    image: "🥕",
    tags: ["zberigannya-produktiv", "ovochi", "pobut"]
  }
];

const articleTags = {
  "zberigannya-produktiv": "Зберігання продуктів",
  "ovochi": "Овочі",
  "pobut": "Побут"
};

function articleCard(article) {
  const card = document.createElement("article");
  card.className = "article-card";

  const image = document.createElement("a");
  image.className = "card-image placeholder-image produce";
  image.href = article.url;
  image.setAttribute("aria-label", `Відкрити публікацію: ${article.title}`);
  const imageContent = document.createElement("span");
  imageContent.setAttribute("aria-hidden", "true");
  imageContent.textContent = article.image;
  image.append(imageContent);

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
  if (latest) renderCards(latest, publishedArticles);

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
      .filter(article => article.url !== current.url)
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
