// EstoqueFácil: comportamento da interface (validação no navegador, confirmações e alertas).
// A validação definitiva sempre acontece no servidor; aqui ela só agiliza o retorno ao usuário.
(function () {
  "use strict";

  // Menu no celular
  document.querySelectorAll("[data-alternar-menu]").forEach(function (botao) {
    botao.addEventListener("click", function () {
      document.getElementById("menu").classList.toggle("aberto");
    });
  });

  // Fechar mensagens e esconder automaticamente as de sucesso
  document.querySelectorAll("[data-fechar-alerta]").forEach(function (botao) {
    botao.addEventListener("click", function () { botao.parentElement.remove(); });
  });
  document.querySelectorAll(".alerta-sucesso, .alerta-info").forEach(function (alerta) {
    setTimeout(function () {
      alerta.style.opacity = "0";
      setTimeout(function () { alerta.remove(); }, 400);
    }, 5000);
  });

  // Confirmação antes de excluir
  document.querySelectorAll("form[data-confirmar]").forEach(function (form) {
    form.addEventListener("submit", function (evento) {
      if (!window.confirm(form.dataset.confirmar + "\nEsta ação não pode ser desfeita.")) {
        evento.preventDefault();
      }
    });
  });

  // Validação dos formulários
  function mensagemDeErro(campo) {
    var v = campo.validity;
    if (v.valueMissing) return "Campo obrigatório.";
    if (v.typeMismatch && campo.type === "email") return "Informe um e-mail válido.";
    if (v.tooShort) return "Mínimo de " + campo.minLength + " caracteres.";
    if (v.rangeUnderflow) return "O valor mínimo é " + campo.min + ".";
    if (v.rangeOverflow) return "O valor máximo é " + Number(campo.max).toLocaleString("pt-BR") + ".";
    if (v.stepMismatch || v.badInput) return "Informe um número inteiro.";
    if (v.patternMismatch) return campo.title || "Formato inválido.";
    if (v.customError) return campo.validationMessage;
    return "";
  }

  function mostrarErro(campo, mensagem) {
    var existente = campo.parentElement.querySelector(".erro-campo[data-para='" + campo.id + "']");
    if (existente) existente.remove();
    campo.classList.toggle("invalido", Boolean(mensagem));
    if (mensagem) {
      var p = document.createElement("p");
      p.className = "erro-campo";
      p.dataset.para = campo.id;
      p.textContent = mensagem;
      campo.insertAdjacentElement("afterend", p);
    }
  }

  var validadoresExtras = [];

  function validarExtras(campo) {
    campo.setCustomValidity("");
    validadoresExtras.forEach(function (validar) { validar(campo); });
    // Só espaços em um campo obrigatório conta como vazio (o servidor também recusa).
    if (campo.required && campo.type !== "password" && campo.value && !campo.value.trim()) {
      campo.setCustomValidity("Campo obrigatório.");
    }
    if (campo.dataset.igualA) {
      var outro = document.getElementById(campo.dataset.igualA);
      if (outro && campo.value !== outro.value) campo.setCustomValidity("As senhas não conferem.");
    }
    if (campo.hasAttribute("data-preco") && campo.value.trim()) {
      var texto = campo.value.trim().replace("R$", "").replace(/\s/g, "");
      if (texto.indexOf(",") >= 0) texto = texto.replace(/\./g, "").replace(",", ".");
      var numero = Number(texto);
      if (isNaN(numero)) campo.setCustomValidity("Preço inválido. Use o formato 12,50.");
      else if (numero < 0) campo.setCustomValidity("O preço não pode ser negativo.");
    }
  }

  document.querySelectorAll("form[data-validar]").forEach(function (form) {
    var campos = form.querySelectorAll("input[id], select[id], textarea[id]");
    campos.forEach(function (campo) {
      campo.addEventListener("blur", function () {
        validarExtras(campo);
        mostrarErro(campo, mensagemDeErro(campo));
      });
    });
    form.addEventListener("submit", function (evento) {
      var primeiroInvalido = null;
      campos.forEach(function (campo) {
        validarExtras(campo);
        var msg = mensagemDeErro(campo);
        mostrarErro(campo, msg);
        if (msg && !primeiroInvalido) primeiroInvalido = campo;
      });
      if (primeiroInvalido) {
        evento.preventDefault();
        primeiroInvalido.focus();
      }
    });
  });

  // Formulário de movimentação: mostra o estoque disponível e avisa sobre saída maior que o estoque
  var formMov = document.querySelector("[data-form-movimentacao]");
  if (formMov) {
    var produto = formMov.querySelector("#produto_id");
    var quantidade = formMov.querySelector("#quantidade");
    var info = formMov.querySelector("#info-estoque");

    var situacao = function () {
      var opcao = produto.options[produto.selectedIndex];
      if (!opcao || !opcao.value) return null;
      var tipo = formMov.querySelector("input[name=tipo]:checked").value;
      var disponivel = Number(opcao.dataset.estoque);
      var qtd = Number(quantidade.value || 0);
      return { tipo: tipo, disponivel: disponivel, qtd: qtd, excede: tipo === "SAIDA" && qtd > disponivel };
    };

    validadoresExtras.push(function (campo) {
      var s = campo === quantidade ? situacao() : null;
      if (s && s.excede) campo.setCustomValidity("Quantidade maior que o estoque disponível.");
    });

    var atualizar = function () {
      var s = situacao();
      validarExtras(quantidade);
      info.classList.remove("alerta-texto");
      if (!s) { info.textContent = ""; return; }
      if (s.excede) {
        info.textContent = "Estoque insuficiente: disponível " + s.disponivel + ", solicitado " + s.qtd + ".";
        info.classList.add("alerta-texto");
      } else if (s.tipo === "SAIDA") {
        info.textContent = "Disponível para saída: " + s.disponivel + " unidade(s).";
      } else {
        info.textContent = "Estoque atual: " + s.disponivel + ". Após a entrada: " + (s.disponivel + s.qtd) + ".";
      }
    };
    produto.addEventListener("change", atualizar);
    quantidade.addEventListener("input", atualizar);
    formMov.querySelectorAll("input[name=tipo]").forEach(function (r) { r.addEventListener("change", atualizar); });
    atualizar();
  }
})();
