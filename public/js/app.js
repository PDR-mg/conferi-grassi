/* Conferi+ Grassi · JavaScript puro (sem bibliotecas).
   Tudo aqui é melhoria de uso: as regras (cálculo, validação e permissão)
   são sempre conferidas de novo no servidor. */
(function () {
  "use strict";

  const brl = (valor) => {
    const texto = Math.abs(valor).toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    return (valor < -0.004 ? "− " : "") + "R$ " + texto;
  };

  /* Menu do celular */
  const botaoMenu = document.querySelector("[data-menu]");
  const menu = document.getElementById("menu");
  if (botaoMenu && menu) {
    botaoMenu.addEventListener("click", () => {
      const aberto = menu.classList.toggle("aberto");
      botaoMenu.setAttribute("aria-expanded", String(aberto));
    });
  }

  /* Avisos de sucesso somem sozinhos */
  document.querySelectorAll(".aviso.success[data-some], .aviso.info[data-some]").forEach((aviso) => {
    setTimeout(() => aviso.classList.add("sumindo"), 5000);
    setTimeout(() => aviso.remove(), 5500);
  });

  /* Mostrar/ocultar senha no login */
  document.querySelectorAll("[data-mostrar-senha]").forEach((botao) => {
    const campo = botao.parentElement.querySelector("input");
    botao.addEventListener("click", () => {
      const oculto = campo.type === "password";
      campo.type = oculto ? "text" : "password";
      botao.textContent = oculto ? "Ocultar" : "Mostrar";
      botao.setAttribute("aria-label", oculto ? "Ocultar senha" : "Mostrar senha");
    });
  });

  /* Confirmação antes de inativar/ativar */
  document.querySelectorAll("form[data-confirmar]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!window.confirm(form.dataset.confirmar)) e.preventDefault();
    });
  });

  /* Busca instantânea na tabela de produtos */
  document.querySelectorAll("[data-filtro-tabela]").forEach((campo) => {
    const tabela = document.querySelector(campo.dataset.filtroTabela);
    if (!tabela) return;
    const linhas = tabela.querySelectorAll("tbody tr[data-busca]");
    const semResultado = tabela.parentElement.querySelector("[data-sem-resultado]");
    const normalizar = (t) => t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
    campo.addEventListener("input", () => {
      const termo = normalizar(campo.value.trim());
      let visiveis = 0;
      linhas.forEach((linha) => {
        const mostra = normalizar(linha.dataset.busca).includes(termo);
        linha.hidden = !mostra;
        if (mostra) visiveis++;
      });
      if (semResultado) semResultado.hidden = visiveis > 0;
    });
  });

  /* Prévia da imagem no cadastro de produto */
  document.querySelectorAll("input[type=file][data-previa]").forEach((campo) => {
    const previa = document.querySelector(campo.dataset.previa);
    campo.addEventListener("change", () => {
      const arquivo = campo.files && campo.files[0];
      if (!arquivo || !previa) return;
      if (arquivo.size > 2 * 1024 * 1024) {
        alert("A imagem deve ter no máximo 2 MB.");
        campo.value = "";
        return;
      }
      previa.src = URL.createObjectURL(arquivo);
      previa.hidden = false;
    });
  });

  /* Ocorrência: mostra os dois produtos lado a lado e a prévia do cálculo */
  const formOcorrencia = document.getElementById("form-ocorrencia");
  if (formOcorrencia) {
    const correto = formOcorrencia.querySelector("#id_produto_correto");
    const errado = formOcorrencia.querySelector("#id_produto_errado");
    const quantidade = formOcorrencia.querySelector("#id_quantidade");
    const resultado = formOcorrencia.querySelector("[data-resultado]");
    const valor = resultado.querySelector("[data-valor]");
    const explicacao = resultado.querySelector("[data-explicacao]");

    const lerQuantidade = () => {
      const texto = (quantidade.value || "").trim().replace(",", ".");
      return /^\d+(\.\d{1,3})?$/.test(texto) ? parseFloat(texto) : NaN;
    };

    const atualizarCartao = (select) => {
      const cartao = select.parentElement.querySelector("[data-cartao]");
      const opcao = select.selectedOptions[0];
      const img = cartao.querySelector("img");
      if (!opcao || !opcao.value) {
        img.hidden = true;
        cartao.querySelector("[data-nome]").textContent = "—";
        cartao.querySelector("[data-preco]").textContent = "";
        return;
      }
      img.src = opcao.dataset.img;
      img.alt = opcao.dataset.nome;
      img.hidden = !opcao.dataset.img;
      cartao.querySelector("[data-nome]").textContent = opcao.dataset.nome;
      cartao.querySelector("[data-preco]").textContent = brl(parseFloat(opcao.dataset.preco));
    };

    const recalcular = () => {
      atualizarCartao(correto);
      atualizarCartao(errado);
      resultado.classList.remove("perda", "a-mais");
      const oc = correto.selectedOptions[0];
      const oe = errado.selectedOptions[0];
      const qtd = lerQuantidade();
      if (!oc || !oc.value || !oe || !oe.value) {
        valor.textContent = "R$ 0,00";
        explicacao.textContent = "Escolha os dois produtos e a quantidade.";
        return;
      }
      if (oc.value === oe.value) {
        valor.textContent = "—";
        explicacao.textContent = "O produto lançado deve ser diferente do correto.";
        return;
      }
      if (!(qtd > 0)) {
        valor.textContent = "—";
        explicacao.textContent = "Informe uma quantidade maior que zero (ex.: 3 ou 1,5).";
        return;
      }
      const pc = parseFloat(oc.dataset.preco);
      const pe = parseFloat(oe.dataset.preco);
      // Centavos inteiros evitam erro de arredondamento do ponto flutuante.
      const dif = Math.round((Math.round(pc * 100) - Math.round(pe * 100)) * qtd) / 100;
      valor.textContent = brl(dif);
      const qtdTexto = String(qtd).replace(".", ",");
      explicacao.textContent = `(${brl(pc)} − ${brl(pe)}) × ${qtdTexto} · ` +
        (dif > 0 ? "a loja deixou de receber" : dif < 0 ? "o cliente pagou a mais" : "sem diferença");
      if (dif > 0) resultado.classList.add("perda");
      if (dif < 0) resultado.classList.add("a-mais");
    };

    [correto, errado].forEach((s) => s.addEventListener("change", recalcular));
    quantidade.addEventListener("input", recalcular);
    formOcorrencia.addEventListener("reset", () => setTimeout(recalcular, 0));

    // Impede envio duplo (clique duplo no botão)
    formOcorrencia.addEventListener("submit", () => {
      const botao = formOcorrencia.querySelector("button[type=submit]");
      setTimeout(() => { botao.disabled = true; botao.textContent = "Registrando…"; }, 0);
    });
    recalcular();
  }

  /* Barras do ranking animam ao carregar */
  requestAnimationFrame(() => {
    document.querySelectorAll(".barra").forEach((b) => b.classList.add("pronta"));
  });
})();
