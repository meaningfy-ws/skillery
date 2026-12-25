'use strict'

// Each screen is one function that replaces the content of <main>. Data comes from window.DATA and
// goes in as textContent; each data row is an <li> or a table body row. Menus stay outside <main>.
const main = document.querySelector('main')

function element(tag, text) {
  const node = document.createElement(tag)
  node.textContent = text
  return node
}

function home() {
  main.replaceChildren(element('h1', 'Home'), element('p', 'No screens yet.'))
}

if (window.DATA === undefined) {
  main.replaceChildren(element('p', 'No data: run the model step.'))
} else {
  home()
}
