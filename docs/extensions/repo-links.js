'use strict'

// Pages link to repository files on `develop`, so that they work when read on GitHub. In the built
// site such a link leads to the file at the built commit: DOCS_REF, else `develop`.
const LINK = /(href="https:\/\/github\.com\/meaningfy-ws\/skillery\/(?:blob|tree)\/)develop(?=[/"#?])/g

module.exports.register = function () {
  this.on('documentsConverted', ({ contentCatalog }) => {
    const ref = process.env.DOCS_REF || 'develop'
    for (const page of contentCatalog.getPages((page) => page.out)) {
      page.contents = Buffer.from(page.contents.toString().replace(LINK, (_, base) => base + ref))
    }
  })
}
