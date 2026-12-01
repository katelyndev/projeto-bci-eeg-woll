
const rosto = document.querySelector(".rosto");
const botaoIniciar = document.getElementById("iniciar");
const botaoParar = document.getElementById("parar");
const statusTexto = document.getElementById("status");

let intervalo = null;
let indice = 0;
let potencias = [];

async function carregarDados() {
    const resposta = await fetch("dados_delta.json");

    if (!resposta.ok) {
        throw new Error("Não foi possível carregar os dados Delta.");
    }

    const dados = await resposta.json();

    // Inicialmente, utilizaremos o canal Fpz-Cz
    // durante o sono profundo.
    potencias = dados["Sono profundo"]["Fpz-Cz_uV"];

    if (!Array.isArray(potencias) || potencias.length === 0) {
        throw new Error("Nenhuma janela Delta disponível.");
    }
}

function atualizarRosto() {
    if (indice >= potencias.length) {
        pararDemonstracao();
        statusTexto.textContent = "Reprodução concluída.";
        return;
    }

    const potencia = potencias[indice];

    // Escala ilustrativa, ajustável após avaliar os dados.
    const limiteInferior = 100;
    const limiteSuperior = 1000;

    const nivel = Math.max(
        0,
        Math.min(
            1,
            (potencia - limiteInferior) /
            (limiteSuperior - limiteInferior)
        )
    );

    // Aumenta o fechamento conforme a potência Delta.
    rosto.style.setProperty("--fechamento", nivel);

    rosto.classList.toggle("dormindo", nivel >= 0.5);

    statusTexto.textContent =
        `Janela ${indice + 1}/${potencias.length} | ` +
        `Potência Delta: ${potencia.toFixed(2)} µV²`;

    indice++;
}

async function iniciarDemonstracao() {
    if (intervalo !== null) return;

    try {
        if (potencias.length === 0) {
            await carregarDados();
        }

        indice = 0;
        atualizarRosto();

        intervalo = setInterval(atualizarRosto, 1500);
    } catch (erro) {
        statusTexto.textContent = "Erro: " + erro.message;
        console.error(erro);
    }
}

function pararDemonstracao() {
    clearInterval(intervalo);
    intervalo = null;

    rosto.classList.remove("dormindo");
    rosto.style.setProperty("--fechamento", 0);

    statusTexto.textContent = "Demonstração parada.";
}

botaoIniciar.addEventListener("click", iniciarDemonstracao);
botaoParar.addEventListener("click", pararDemonstracao);
