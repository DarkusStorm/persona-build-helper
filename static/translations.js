const textosEstaticos = {
    "en-us": {
        characteristic_label: "Characteristic",
        trait_label: "Trait",
        rec_equip: "Recommended Equipment",
        wildcard_desc: "Wild Card User: Flexible Persona slots. Check recommended equipment below.",
        joker_wildcard_desc: "Wild Card User: Flexible Persona slots and Traits (both depend on the equipped Persona). Check recommended equipment below."
    },
    "pt-br": {
        characteristic_label: "Característica",
        trait_label: "Trait",
        rec_equip: "Equipamentos Recomendados",
        wildcard_desc: "Usuário de Wild Card: Slots de Persona flexíveis. Confira os equipamentos recomendados abaixo.",
        joker_wildcard_desc: "Usuário de Wild Card: Slots de Persona e Traits flexíveis (ambos dependem da Persona equipada). Confira os equipamentos recomendados abaixo."
    }
};

function aplicarTraducao(idioma) {
    const lang = textosEstaticos[idioma] ? idioma : "en-us";
    const dicionario = textosEstaticos[lang];

    document.documentElement.lang = lang;

    // 1. Traduz textos fixos da interface (suporta data-chave e data-i18n)
    document.querySelectorAll("[data-chave], [data-i18n]").forEach((el) => {
        const chave = el.dataset.chave || el.dataset.i18n;
        if (dicionario[chave]) {
            el.textContent = dicionario[chave];
        }
    });

    // 2. Traduz conteúdos dinâmicos vindos do SQLite (.traduzir-db)
    document.querySelectorAll(".traduzir-db").forEach((el) => {
        const texto = lang === "pt-br"
            ? (el.dataset.pt || el.dataset.en)
            : el.dataset.en;

        if (texto) {
            el.textContent = texto;
        }
    });
}

function optionSelect() {
    const select = document.getElementById("language");
    if (!select) return;

    const idiomaEscolhido = select.value;
    localStorage.setItem("idioma", idiomaEscolhido);
    aplicarTraducao(idiomaEscolhido);
}

function inicializarIdioma() {
    const idiomaSalvo = localStorage.getItem("idioma") || "en-us";
    const select = document.getElementById("language");

    if (select) {
        select.value = idiomaSalvo;
    }

    aplicarTraducao(idiomaSalvo);
}

if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", inicializarIdioma);
} else {
    inicializarIdioma();
}