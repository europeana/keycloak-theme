document.addEventListener("DOMContentLoaded", () => {

   // Workaround for required multiselect checkbox validation in Keycloak.
   //
   // Keycloak introduced hidden empty inputs to support clearing checkbox
   // selections (issues #35352 and PR #35552).
   //
   // However, AttributeRequiredByMetadataValidator rejects any blank
   // value, even when a valid selected value is also present (#40174).
   //
   // Disable the hidden input when the checkbox is checked, but preserve
   // it when unchecked so that explicit empty submissions remain possible.
   //
   // Applies to both registration and required-action profile updates.
   // Reassess when upgrading Keycloak beyond 26.8.2.

   for (const name of ["ageconfirm", "terms"]) {
      const checkbox = document.getElementById(`${name}-true`);
      const emptyInput = document.getElementById(`${name}-empty`);

      if (checkbox && emptyInput) {
         const sync = () => {
            emptyInput.disabled = checkbox.checked;
         };

         checkbox.addEventListener("change", sync);
         sync();
      }
   }

   const termsLabel = document.querySelector('label[for="terms-true"]');

   if (termsLabel) {
      const urls = {
         terms: "https://www.europeana.eu/rights/terms-of-use",
         privacy: "https://www.europeana.eu/rights/privacy-statement"
      };

      const text = termsLabel.textContent;
      const pattern = /\[\[(terms|privacy):([^\]]*)\]\]/g;
      const fragment = document.createDocumentFragment();

      let lastIndex = 0;

      for (const match of text.matchAll(pattern)) {
         fragment.append(document.createTextNode(
            text.slice(lastIndex, match.index)
         ));

         const link = document.createElement("a");
         link.href = urls[match[1]];
         link.textContent = match[2];
         link.target = "_blank";
         link.rel = "noopener noreferrer";

         fragment.append(link);
         lastIndex = match.index + match[0].length;
      }

      fragment.append(document.createTextNode(text.slice(lastIndex)));
      termsLabel.replaceChildren(fragment);
   }
});
