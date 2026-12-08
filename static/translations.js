const textosEstaticos = {
    "en-us": {
        characteristic_label: "Characteristic",
        trait_label: "Trait",
        weapon_label: "Weapon",
        affinities_label: "Elemental Affinities",
        rec_skills: "Recommended Skills",
        rec_equip: "Recommended Equipment",
        wildcard_desc: "Wild Card User: Flexible Persona slots. Check recommended equipment below.",
        joker_wildcard_desc: "Wild Card User: Flexible Persona slots and Traits (both depend on the equipped Persona). Check recommended equipment below.",
        // Afinidades
        aff_wk: "WK",
        aff_str: "STR",
        aff_nul: "NUL",
        aff_rpl: "RPL",
        aff_dr: "DR",
        // Elementos
        elem_slash: "Slash",
        elem_strike: "Strike",
        elem_pierce: "Pierce",
        elem_physical: "Physical",
        elem_gun: "Gun",
        elem_fire: "Fire",
        elem_ice: "Ice",
        elem_elec: "Elec",
        elem_wind: "Wind",
        elem_psy: "Psy",
        elem_nuke: "Nuke",
        elem_light: "Light",
        elem_bless: "Bless",
        elem_dark: "Dark",
        elem_curse: "Curse",
        elem_almighty: "Almighty",
        elem_recovery: "Recovery",
        elem_support: "Support",
        elem_ailment: "Ailment",
        elem_passive: "Passive"
    },
    "pt-br": {
        characteristic_label: "Característica",
        trait_label: "Trait",
        weapon_label: "Arma",
        affinities_label: "Afinidades Elementais",
        rec_skills: "Habilidades Recomendadas",
        rec_equip: "Equipamentos Recomendados",
        wildcard_desc: "Usuário de Wild Card: Slots de Persona flexíveis. Confira os equipamentos recomendados abaixo.",
        joker_wildcard_desc: "Usuário de Wild Card: Slots de Persona e Traits flexíveis (ambos dependem da Persona equipada). Confira os equipamentos recomendados abaixo.",
        // Afinidades
        aff_wk: "FRQ",
        aff_str: "RES",
        aff_nul: "NUL",
        aff_rpl: "REF",
        aff_dr: "ABS",
        // Elementos
        elem_slash: "Cortante",
        elem_strike: "Contundente",
        elem_pierce: "Perfurante",
        elem_physical: "Físico",
        elem_gun: "Arma de Fogo",
        elem_fire: "Fogo",
        elem_ice: "Gelo",
        elem_elec: "Elétrico",
        elem_wind: "Vento",
        elem_psy: "Psíquico",
        elem_nuke: "Nuclear",
        elem_light: "Luz",
        elem_bless: "Bênção",
        elem_dark: "Trevas",
        elem_curse: "Maldição",
        elem_almighty: "Onipotente",
        elem_recovery: "Recuperação",
        elem_support: "Suporte",
        elem_ailment: "Aflição",
        elem_passive: "Passiva"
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