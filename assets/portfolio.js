const printButton = document.getElementById("print-portfolio");
const printFigures = document.getElementById("print-figures");
const galleries = document.querySelectorAll(".project-gallery");
const printImages = [];

galleries.forEach(gallery => {
    const project = gallery.closest(".project");
    const group = document.createElement("section");
    group.className = "print-figure-group";
    const heading = document.createElement("h3");
    heading.textContent = project.querySelector(".project-heading h3").textContent;
    const grid = document.createElement("div");
    grid.className = "print-figure-grid";

    gallery.querySelectorAll(".gallery-item").forEach(item => {
        const figure = document.createElement("figure");
        const image = item.querySelector("img").cloneNode();
        image.loading = "eager";
        const caption = document.createElement("figcaption");
        caption.textContent = item.querySelector(".gallery-caption").textContent;
        figure.append(image, caption);
        grid.append(figure);
        printImages.push(image);
    });

    group.append(heading, grid);
    printFigures.append(group);
});

printImages.push(document.querySelector(".featured-image img"));
printButton.hidden = false;
printButton.addEventListener("click", async () => {
    printButton.disabled = true;
    try {
        await Promise.allSettled(printImages.map(image => image.decode()));
        window.print();
    } finally {
        printButton.disabled = false;
    }
});

const lightbox = document.getElementById("lightbox");
const lightboxImage = document.getElementById("lightbox-image");
const lightboxCaption = document.getElementById("lightbox-caption");
const lightboxCounter = document.getElementById("lightbox-counter");
let galleryItems = [];
let imageIndex = 0;

function showImage(nextIndex) {
    imageIndex = (nextIndex + galleryItems.length) % galleryItems.length;
    const item = galleryItems[imageIndex];
    lightboxImage.src = item.href;
    lightboxImage.alt = item.querySelector("img").alt;
    lightboxCaption.textContent = item.querySelector(".gallery-caption").textContent;
    lightboxCounter.textContent = `${imageIndex + 1} of ${galleryItems.length}`;
}

galleries.forEach(gallery => {
    const items = Array.from(gallery.querySelectorAll(".gallery-item"));
    items.forEach((item, index) => {
        item.addEventListener("click", event => {
            if (typeof lightbox.showModal !== "function" || event.metaKey ||
                event.ctrlKey || event.shiftKey || event.altKey) return;

            event.preventDefault();
            galleryItems = items;
            showImage(index);
            lightbox.showModal();
        });
    });
});

document.getElementById("lightbox-close").addEventListener("click", () => lightbox.close());
document.getElementById("lightbox-previous").addEventListener("click", () => showImage(imageIndex - 1));
document.getElementById("lightbox-next").addEventListener("click", () => showImage(imageIndex + 1));

lightbox.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft") {
        showImage(imageIndex - 1);
    } else if (event.key === "ArrowRight") {
        showImage(imageIndex + 1);
    }
});

lightbox.addEventListener("click", event => {
    if (event.target === lightbox) {
        const bounds = lightbox.getBoundingClientRect();
        if (event.clientX < bounds.left || event.clientX > bounds.right ||
            event.clientY < bounds.top || event.clientY > bounds.bottom) {
            lightbox.close();
        }
    }
});
