// inhections.js

document.addEventListener("DOMContentLoaded", function () {
    document.body.addEventListener("click", function (event) {
        // Find the closest anchor tag relative to the clicked element
        const link = event.target.closest("a");
        if (!link) {
            return;
        }

        const href = link.getAttribute("href");
        if (!href) {
            return;
        }

        if (href.startsWith("sound://")) {
            // Prevent default link navigation
            event.preventDefault();

            // Construct the audio source path
            const audioSrc = "/" + href.substring("sound://".length);

            // Create a new HTML5 Audio object programmatically
            const audio = new Audio(audioSrc);

            // Play the audio and gracefully handle browser autoplay restrictions
            audio.play().catch(err => {
                console.error("Playback failed:", err);
            });
        } else if (href.startsWith("/#")){
            event.preventDefault();
            // console.log(`${location.href} new hash ${href.slice(1)}`)
            location.hash = href.slice(1)
        }
    });
});

// function getActualContentHeight() {
//   const body = document.body;
//   const bodyStyle = getComputedStyle(body);
//   const bottomPadding = parseFloat(bodyStyle.paddingBottom) || 0;
//   const bottomMargin = parseFloat(bodyStyle.marginBottom) || 0;

//   let maxBottom = body.getBoundingClientRect().bottom;

//   for (const el of body.querySelectorAll("*")) {
//     const rect = el.getBoundingClientRect();
//     if (rect.height > 0 && rect.bottom > maxBottom) {
//       maxBottom = rect.bottom;
//     }
//   }

//   // Convert viewport-relative bottom to document height
//   const scrollTop = window.scrollY || document.documentElement.scrollTop;
//   return Math.ceil(maxBottom + scrollTop + bottomPadding + bottomMargin);
// }

function sendHeight() {
    let height = Math.min(
        document.documentElement.scrollHeight,
        document.body ? document.body.scrollHeight : 50
    );
    // let height = Math.ceil(document.body.getBoundingClientRect().height);
    // const bodyStyle = getComputedStyle(document.body);
    // const topPadding = parseFloat(bodyStyle.paddingtop) || 0;
    // const topMargin = parseFloat(bodyStyle.margintop) || 0;
    // const bottomPadding = parseFloat(bodyStyle.paddingBottom) || 0;
    // const bottomMargin = parseFloat(bodyStyle.marginBottom) || 0;
    // height+=topPadding+topMargin+bottomPadding+bottomMargin;
    // let height = getActualContentHeight();
    console.log(`sendHeight ${height} of ${location.href}`);
    window.parent.postMessage({ type: "setObjectHeight", height }, "*");
}

window.addEventListener("load", sendHeight);
window.addEventListener("resize", sendHeight);


function goToHashAfterRender(hash) {
  requestAnimationFrame(() => {
    setTimeout(() => {
      const id = decodeURIComponent(hash.replace(/^#/, ""));
      let el = document.getElementById(id) || document.getElementsByName(id)[0]
      if (el) {
        el.scrollIntoView({ block: "start" });
        console.log(`scrollIntoView ${id}`)
      } else {
        console.log(`Can't find element with id/name ${id}`)
      }
    }, 50);
  });
}
window.addEventListener("hashchange", (event) => {
  goToHashAfterRender(window.location.hash);
});

// Optional: also jump if a hash is already present when the card/page loads
document.addEventListener("DOMContentLoaded", () => {
  if (window.location.hash) {
    goToHashAfterRender(window.location.hash);
  }
});