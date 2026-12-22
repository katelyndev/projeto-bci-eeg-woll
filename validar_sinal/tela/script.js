// mostra as janelas de exemplo uma de cada vez 
// lê o arquivo exemplos_teste_tela.json e atualiza a tela a cada 3 segundos

// arquivo de dados que a tela lê; troque aqui para usar outra fonte
// const ARQUIVO_DADOS = "janelas_reais.json"; 
//const ARQUIVO_DADOS = "exemplos_sono_teste.json"; 
//const ARQUIVO_DADOS = "janelas_sono_SC4001E0.json";
 const ARQUIVO_DADOS = "janelas_sono_SC4011E0.json";


// cria a variavel janelas e comeca ela com uma lista vazia []
let janelas = [];

// Guarda os dados de cruzamento das métricas do Matheus.
let cruzamento = [];

// Identifica o participante correspondente ao arquivo atual.
const PARTICIPANTE_ATUAL = "Participante 2";

// Posição da janela exibida na sequência.
let posicao = 0;
let temporizadorJanelas = null;
let instanciasGraficos = [];

function destruirGraficos() {
    for (const grafico of instanciasGraficos) {
        if (grafico && typeof grafico.destroy === "function") {
            grafico.destroy();
        }
    }
    instanciasGraficos = [];
}

function registrarGrafico(contexto, configuracao) {
    const grafico = new Chart(contexto, configuracao);
    instanciasGraficos.push(grafico);
    return grafico;
}

class ErroCarregamento extends Error {
    constructor(tipo, recurso, mensagem) {
        super(mensagem);
        this.name = "ErroCarregamento";
        this.tipo = tipo;
        this.recurso = recurso;
    }
}

// Busca e interpreta JSON, distinguindo transporte, status HTTP e sintaxe.
async function buscarJson(url, recurso) {
    let resposta;

    try {
        resposta = await fetch(url);
    } catch (erro) {
        throw new ErroCarregamento(
            "rede",
            recurso,
            `Falha de rede ao carregar ${recurso}.`
        );
    }

    if (!resposta.ok) {
        throw new ErroCarregamento(
            "http",
            recurso,
            `Erro HTTP ${resposta.status} ao carregar ${recurso}.`
        );
    }

    try {
        return await resposta.json();
    } catch (erro) {
        throw new ErroCarregamento(
            "json",
            recurso,
            `JSON inválido recebido para ${recurso}.`
        );
    }
}

// Carrega os arquivos utilizados pela tela e só publica os dados após ambos validarem.
async function carregar() {
    janelas = [];
    cruzamento = [];

    const janelasCarregadas = await buscarJson(
        ARQUIVO_DADOS,
        "o arquivo de janelas"
    );

    if (!Array.isArray(janelasCarregadas)) {
        throw new ErroCarregamento(
            "estrutura",
            "o arquivo de janelas",
            "O JSON de janelas precisa conter uma lista."
        );
    }

    // O cruzamento continua obrigatório conforme a decisão aprovada.
    const cruzamentoCarregado = await buscarJson(
        "cruzamento_qualidade_potencias.json",
        "o arquivo auxiliar de métricas"
    );

    if (!Array.isArray(cruzamentoCarregado)) {
        throw new ErroCarregamento(
            "estrutura",
            "o arquivo auxiliar de métricas",
            "O JSON auxiliar precisa conter uma lista."
        );
    }

    janelas = janelasCarregadas;
    cruzamento = cruzamentoCarregado;

    console.log("Janelas carregadas:", janelas.length);
    console.log("Registros do cruzamento:", cruzamento.length);
}

function limparVisualizacaoDeCarga() {
    document.getElementById("arquivo").textContent = "Arquivo: " + ARQUIVO_DADOS;
    document.getElementById("posicao").textContent = "";
    document.getElementById("alertas").innerHTML = "";
    document.getElementById("grade").innerHTML = "";
    document.getElementById("potencias").innerHTML = "";
}

function mostrarFalhaCarregamento(erro) {
    destruirGraficos();
    limparVisualizacaoDeCarga();
    document.getElementById("quadrado").className = "";
    document.getElementById("texto-estado").textContent =
        erro instanceof ErroCarregamento
            ? erro.message
            : "Ocorreu uma falha inesperada ao carregar os dados.";
}

function mostrarListaVazia() {
    destruirGraficos();
    limparVisualizacaoDeCarga();
    document.getElementById("quadrado").className = "aguardando";
    document.getElementById("texto-estado").textContent =
        "Nenhuma janela disponível para exibição.";
}

// traduz o estado do arquivo para o texto qua aparece para o usuario 
function textoDoEstado(estado){
    // se o estado recebido for exatamente igual a "focado" sendo exatamente igual retorna 
    if(estado === "focado") return "Focado"; 
    if(estado === "relaxado") return "Relaxado";
    // "aguardando" = ainda não há análise para esta janela; não é problema no sinal
    if (estado === "aguardando") return "Aguardando análise";
    if (estado === "valida") return "Válida";
    if (estado === "suspensa") return "Suspenso (problema no sinal)";

    return "Sem decisão - problema no sinal";
}

//  traduz o motivo do arquivo para o texto que vai aparecer para o usuario 
function textoDoMotivo(motivo){
    if (motivo === "canal_constante") return "Canal travado";
    if (motivo === "valor_invalido") return "Valor inválido";

    // se nenhum das alternativas acima volta o conteudo original
    return motivo;
}

// troca o estado técnico pela palavra que aparece no cartão
function rotuloDoCartao(estado) {
    if (estado === "ok") return "ok";
    if (estado === "aviso") return "AVISO";
    return "BLOQUEIO";
}

// desenha um cartão para cada canal, com a cor de acordo com os alertas da janela
function desenharGrade(janela) {
    // pega a caixa da grade na página
    const grade = document.getElementById("grade");
    // apaga os cartões da janela anterior
    grade.innerHTML = "";
    // mostra o nome do arquivo que está sendo lido, para não confundir os participantes
    document.getElementById("arquivo").textContent = "Arquivo: " + ARQUIVO_DADOS;

    // para cada canal da lista, na ordem em que ela vem
    janela.canais.forEach((canal) => {
        // procura os alertas que pertencem a esse canal
        const alertasDoCanal = janela.alertas.filter((alerta) => alerta.canal === canal);

        // começa supondo que o canal está sem problema
        let estado = "ok";

        // se houver algum alerta nesse canal, muda o estado
        if (alertasDoCanal.length > 0) {
            // se o canal é usado pela análise, bloqueia; se não, só avisa
            estado = janela.necessarios.includes(canal) ? "bloqueio" : "aviso";
        }

        // cria um elemento novo para o cartão
        const cartao = document.createElement("div");
        // dá ao cartão a classe "cartao" e a classe do estado, por exemplo "cartao bloqueio"
        cartao.className = "cartao " + estado;
        // monta o cartão com nome e situação
        cartao.innerHTML = "<strong>" + canal + "</strong><span>" + rotuloDoCartao(estado) + "</span>";
        // coloca o cartão dentro da grade
        grade.appendChild(cartao);
    });
}



// Desenha a tabela com as potências e métricas dos canais da janela atual.
function desenharPotencias(janela) {

    // Localiza o espaço reservado para a tabela.
    const area = document.getElementById("potencias");

    // Limpa os valores da janela anterior.
    area.innerHTML = "";

    // Obtém as potências da janela atual.
    const potencias = janela.potencias;

    // Verifica se existem potências disponíveis.
    if (!Array.isArray(potencias) || potencias.length === 0) {

        // Cria uma mensagem para informar que não há dados.
        const mensagem = document.createElement("p");

        // Define o texto da mensagem.
        mensagem.textContent = "Não há potências disponíveis para esta janela.";

        // Exibe a mensagem.
        area.appendChild(mensagem);

        // Encerra a função.
        return;
    }

    // Procura o registro do Matheus correspondente ao participante e intervalo.
    const registroCruzamento = cruzamento.find(registro =>
        registro.participante === PARTICIPANTE_ATUAL &&
        Number(registro.intervalo[0]) === Number(janela.intervalo[0]) &&
        Number(registro.intervalo[1]) === Number(janela.intervalo[1])
    );

    // Cria a tabela.
    const tabela = document.createElement("table");

    // Cria o cabeçalho.
    const cabecalho = document.createElement("tr");

    // Define as colunas da tabela.
    const colunas = [
        "Canal",
        "Delta (µV²)",
        "Theta (µV²)",
        "Alfa (µV²)",
        "Beta (µV²)",
        "Amplitude pico a pico (µV)",
        "RMS (µV)"
    ];

    // Cria as células do cabeçalho.
    colunas.forEach(titulo => {

        // Cria uma célula de título.
        const celula = document.createElement("th");

        // Define o texto do título.
        celula.textContent = titulo;

        // Adiciona a célula ao cabeçalho.
        cabecalho.appendChild(celula);
    });

    // Cria a área do cabeçalho.
    const thead = document.createElement("thead");

    // Adiciona a linha de títulos.
    thead.appendChild(cabecalho);

    // Adiciona o cabeçalho à tabela.
    tabela.appendChild(thead);

    // Cria o corpo da tabela.
    const corpo = document.createElement("tbody");

    // Percorre os registros de potência de cada canal.
    potencias.forEach(registro => {

        // Cria uma linha para o canal.
        const linha = document.createElement("tr");

        // Cria a célula do nome do canal.
        const celulaCanal = document.createElement("td");

        // Preenche o nome do canal.
        celulaCanal.textContent = registro.canal;

        // Adiciona o canal à linha.
        linha.appendChild(celulaCanal);

        // Percorre as quatro bandas de frequência.
        ["delta", "theta", "alfa", "beta"].forEach(banda => {

            // Cria uma célula para a potência.
            const celula = document.createElement("td");

            // Obtém o valor da banda.
            const valor = registro[banda];

            // Exibe o valor quando for numérico.
            celula.textContent = typeof valor === "number" && Number.isFinite(valor)
                ? valor.toFixed(2)
                : "—";

            // Adiciona a célula à linha.
            linha.appendChild(celula);
        });

        // Procura as métricas do canal no registro do Matheus.
        const metricas = registroCruzamento?.metricas?.[registro.canal];

        // Obtém amplitude e RMS.
        const valoresMetricas = [
            metricas?.amplitude_pico_a_pico,
            metricas?.rms
        ];

        // Adiciona amplitude e RMS à linha.
        valoresMetricas.forEach(valor => {

            // Cria uma célula para a métrica.
            const celula = document.createElement("td");

            // Exibe o valor ou um traço quando não estiver disponível.
            celula.textContent = typeof valor === "number" && Number.isFinite(valor)
                ? valor.toFixed(2)
                : "—";

            // Adiciona a célula à linha.
            linha.appendChild(celula);
        });

        // Adiciona a linha ao corpo da tabela.
        corpo.appendChild(linha);
    });

    // Adiciona os dados à tabela.
    tabela.appendChild(corpo);

    // Exibe a tabela na página.
    area.appendChild(tabela);
}



// cria a funcao qu vai receber a janela e  abre o bloco todo 
function mostrar(janela){
    // pega o id da pagina e guarda na variavel 
    const quadrado = document.getElementById("quadrado");
    // troca a classe do quadrado pelo estado da janela (focado, relaxado, valida, suspensa ou aguardando)
    quadrado.className = janela.estado;

    // escreve no parágrafo "texto-estado" a frase que corresponde ao estado da janela
    document.getElementById("texto-estado").textContent = textoDoEstado(janela.estado);

    // pega a lista de alertas da pagina e limpa
    const lista = document.getElementById("alertas");
    // apaga os alertas da janela anterior, para não acomular 
    lista.innerHTML = "";

    // percorre cada alerta da janela um de cada vez 
    for (const alerta of janela.alertas){
        // cria um novo item de lista (<li>), que vai ser uma linha de texto na tela
        const item = document.createElement("li");

        // escreve no item o canal, o motivo traduzido e o intervalo do alerta
        item.textContent = alerta.canal + ": " + textoDoMotivo(alerta.motivo)
            + " (" + janela.intervalo[0] + " a " + janela.intervalo[1] + " s)";
        // adiciona o item à lista
        lista.appendChild(item);
        
    }

    // mostra em que janela e em que segundo da gravação estamos
    document.getElementById("posicao").textContent =
    "Janela " + janela.janela + " de " + janelas.length + " (" + janela.intervalo[0] + " a " + janela.intervalo[1] + " s)";

    // desenha os cartões de todos os canais desta janela
    desenharGrade(janela);

    // desenha a tabela com as potências da janela atual
    desenharPotencias(janela);

}

// Organiza as potências de todas as janelas para os gráficos.
function organizarDadosGrafico() {

    // Cria um objeto com uma lista para cada canal EEG.
    const dados = {
        "EEG Fpz-Cz": [],
        "EEG Pz-Oz": []
    };

    // Percorre todas as janelas da gravação.
    for (const janela of janelas) {

        // Percorre os canais que queremos acompanhar.
        for (const canal of Object.keys(dados)) {

            // Procura a potência do canal na janela atual.
            const potencia = janela.potencias.find(
                item => item.canal === canal
            );

            // Adiciona um registro para esse canal.
            dados[canal].push({

                // Guarda o início do intervalo da janela.
                tempo: janela.intervalo[0],

                // Guarda as potências ou null quando não existem.
                delta: potencia ? potencia.delta : null,
                theta: potencia ? potencia.theta : null,
                alfa: potencia ? potencia.alfa : null,
                beta: potencia ? potencia.beta : null

            });
        }
    }

    // Devolve os dados organizados por canal.
    return dados;
}

// desenhar o grafico da potencia delta do canal 
function desenharGraficoDelta(dados){
    // seleciona os dados do canal 
    const dadosCanal = dados["EEG Fpz-Cz"];
    // percorre os registros e extrai os valores de delta 
    const valoresDelta = dadosCanal.map(registro => registro.delta);
    // percorre os registros e extrai o tempo de cada janela
    const tempos = dadosCanal.map(registro => registro.tempo);
    // junta o tempo e a potencia Delta de cada registro 
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.delta
    }));
    // localiza o canvas onde o grafico sera desenhado 
    const canvas = document.getElementById("grafico-delta");
    // obtem o contexto de desenho do canvas
    const contexto = canvas.getContext("2d"); 

    // cria o grafico utilizando a biblioteca chart
    registrarGrafico(contexto, {
        // define que o grafico sera de linhas 
        type: "line",
        // define os dados que serao apresentados no grafico 
        data: {
            // define os pontos que serao desenhados 
            datasets:[{
                // nome da legenda do grafico
                label: "Delta - EEG Fpz-Cz",
                // entrega ao grafico os pontos que organizamos anteriormente
                data: pontos,
                // oculta os circulos na ponta
                pointRadius: 0,
                // Define o tamanho do círculo quando passamos o mouse.
                pointHoverRadius: 5,
                // Aumenta a área em que o mouse consegue detectar cada ponto.
                pointHitRadius: 10
            }]
        },
        // configura a apresentação dos eixos do grafico 
        options: {
            scales: {
                // configura o eixo horizontal para representar o tempo 
                x: {
                    type: "linear",
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },
                y: {
                    // Mantém o zero como base e deixa margem automática acima dos dados.
                    beginAtZero: true,
                    min: 0,
                    grace: "5%",
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },
            interaction: {
                mode: "nearest", //ponto mais proximo do cursor
                intersect: false //indentifica mesmo se o cursor nao entiver sobre ele 
            },
            // configura os elementos add no grafico
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    })
}

// desenhar o grafico da potencia delta do canal 
function desenharGraficoDeltaPz(dados){
    // seleciona os dados do canal 
    const dadosCanal = dados["EEG Pz-Oz"];
    // percorre os registros e extrai os valores de delta 
    const valoresDelta = dadosCanal.map(registro => registro.delta);
    // percorre os registros e extrai o tempo de cada janela
    const tempos = dadosCanal.map(registro => registro.tempo);
    // junta o tempo e a potencia Delta de cada registro 
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.delta
    }));
    // localiza o canvas onde o grafico sera desenhado 
    const canvas = document.getElementById("grafico-delta-pz");
    // obtem o contexto de desenho do canvas
    const contexto = canvas.getContext("2d"); 

    // cria o grafico utilizando a biblioteca chart
    registrarGrafico(contexto, {
        // define que o grafico sera de linhas 
        type: "line",
        // define os dados que serao apresentados no grafico 
        data: {
            // define os pontos que serao desenhados 
            datasets:[{
                // nome da legenda do grafico
                label: "Delta - EEG Pz-Oz",
                // entrega ao grafico os pontos que organizamos anteriormente
                data: pontos,
                // oculta os circulos na ponta
                pointRadius: 0,
                // Define o tamanho do círculo quando passamos o mouse.
                pointHoverRadius: 5,
                // Aumenta a área em que o mouse consegue detectar cada ponto.
                pointHitRadius: 10
            }]
        },
        // configura a apresentação dos eixos do grafico 
        options: {
            scales: {
                // configura o eixo horizontal para representar o tempo 
                x: {
                    type: "linear",
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },
                y: {
                    // começa a escala do zero
                    beginAtZero: true,
                    // define o mesmo limite superior 
                    max: 2500,
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },
            interaction: {
                mode: "nearest", //ponto mais proximo do cursor
                intersect: false //indentifica mesmo se o cursor nao entiver sobre ele 
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    })
}


function desenharGraficoTheta(dados){
    const dadosCanal = dados["EEG Fpz-Cz"];
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.theta
    }));

    const canvas = document.getElementById("grafico-theta");
    const contexto = canvas.getContext("2d");

    registrarGrafico(contexto, {
        type: "line",
        data: {
            datasets:[{
                label: "Theta - EEG Fpz-Cz",
                data: pontos,
                pointRadius: 0,
                pointHoverRadius: 5,
                pointHitRadius: 10,
                spanGaps: false
            }]
        },
        options: {
            scales: {
                x: {
                    type: "linear",
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },
            interaction: {
                mode: "nearest",
                intersect: false
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    });
}

// Desenha o gráfico da potência Theta do canal EEG Pz-Oz.
function desenharGraficoThetaPz(dados) {

    // Seleciona os registros do canal EEG Pz-Oz.
    const dadosCanal = dados["EEG Pz-Oz"];

    // Junta o tempo e a potência Theta de cada registro.
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.theta
    }));

    // Localiza o canvas onde o gráfico será desenhado.
    const canvas = document.getElementById("grafico-theta-pz");

    // Obtém o contexto de desenho do canvas.
    const contexto = canvas.getContext("2d");

    // Cria o gráfico utilizando a biblioteca Chart.js.
    registrarGrafico(contexto, {
        type: "line",
        data: {
            datasets: [{
                // Identifica a banda e o canal no gráfico.
                label: "Theta - EEG Pz-Oz",

                // Fornece os pontos com tempo e potência.
                data: pontos,

                // Não desenha um ponto em cada registro.
                pointRadius: 0,

                // Aumenta o ponto quando o mouse passa sobre ele.
                pointHoverRadius: 5,

                // Define a área de detecção dos pontos.
                pointHitRadius: 10,

                // Impede que a linha atravesse janelas sem potência.
                spanGaps: false
            }]
        },
        options: {
            scales: {
                // Configura o eixo horizontal para representar o tempo.
                x: {
                    type: "linear",
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },

                // Configura o eixo vertical para representar a potência.
                y: {
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },

            // Permite localizar o ponto mais próximo do mouse.
            interaction: {
                mode: "nearest",
                intersect: false
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    });
}

// Desenha o gráfico da potência Alfa do canal EEG Fpz-Cz.
function desenharGraficoAlfa(dados) {

    // Seleciona os dados do canal EEG Fpz-Cz.
    const dadosCanal = dados["EEG Fpz-Cz"];

    // Junta o tempo e a potência Alfa de cada registro.
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.alfa
    }));

    // Localiza o canvas onde o gráfico será desenhado.
    const canvas = document.getElementById("grafico-alfa");

    // Obtém o contexto de desenho do canvas.
    const contexto = canvas.getContext("2d");

    // Cria o gráfico utilizando a biblioteca Chart.js.
    registrarGrafico(contexto, {
        type: "line",
        data: {
            datasets: [{
                // Identifica a banda e o canal no gráfico.
                label: "Alfa - EEG Fpz-Cz",

                // Fornece os pontos com tempo e potência.
                data: pontos,

                // Não desenha um ponto em cada registro.
                pointRadius: 0,

                // Aumenta o ponto quando o mouse passa sobre ele.
                pointHoverRadius: 5,

                // Define a área de detecção dos pontos.
                pointHitRadius: 10,

                // Impede que a linha atravesse janelas sem potência.
                spanGaps: false
            }]
        },
        options: {
            scales: {
                x: {
                    // Define o eixo horizontal como numérico.
                    type: "linear",

                    // Identifica o eixo do tempo.
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },
                y: {
                    // Identifica o eixo da potência.
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },

            // Permite localizar o ponto mais próximo do mouse.
            interaction: {
                mode: "nearest",
                intersect: false
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    });
}

// Desenha o gráfico da potência Alfa do canal EEG Pz-Oz.
function desenharGraficoAlfaPz(dados) {

    // Seleciona os registros do canal EEG Pz-Oz.
    const dadosCanal = dados["EEG Pz-Oz"];

    // Junta o tempo e a potência Alfa de cada registro.
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.alfa
    }));

    // Localiza o canvas onde o gráfico será desenhado.
    const canvas = document.getElementById("grafico-alfa-pz");

    // Obtém o contexto de desenho do canvas.
    const contexto = canvas.getContext("2d");

    // Cria o gráfico utilizando a biblioteca Chart.js.
    registrarGrafico(contexto, {
        type: "line",
        data: {
            datasets: [{
                // Identifica a banda e o canal no gráfico.
                label: "Alfa - EEG Pz-Oz",

                // Fornece os pontos com tempo e potência.
                data: pontos,

                // Não desenha um ponto em cada registro.
                pointRadius: 0,

                // Aumenta o ponto quando o mouse passa sobre ele.
                pointHoverRadius: 5,

                // Define a área de detecção dos pontos.
                pointHitRadius: 10,

                // Impede que a linha atravesse janelas sem potência.
                spanGaps: false
            }]
        },
        options: {
            scales: {
                // Configura o eixo horizontal para representar o tempo.
                x: {
                    type: "linear",
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },

                // Configura o eixo vertical para representar a potência.
                y: {
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },

            // Permite localizar o ponto mais próximo do mouse.
            interaction: {
                mode: "nearest",
                intersect: false
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    });
}

// Desenha o gráfico da potência Beta do canal EEG Fpz-Cz.
function desenharGraficoBeta(dados) {

    // Seleciona os dados do canal EEG Fpz-Cz.
    const dadosCanal = dados["EEG Fpz-Cz"];

    // Junta o tempo e a potência Beta de cada registro.
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.beta
    }));

    // Localiza o canvas onde o gráfico será desenhado.
    const canvas = document.getElementById("grafico-beta");

    // Obtém o contexto de desenho do canvas.
    const contexto = canvas.getContext("2d");

    // Cria o gráfico utilizando a biblioteca Chart.js.
    registrarGrafico(contexto, {
        type: "line",
        data: {
            datasets: [{
                // Identifica a banda e o canal no gráfico.
                label: "Beta - EEG Fpz-Cz",

                // Fornece os pontos com tempo e potência.
                data: pontos,

                // Não desenha um ponto em cada registro.
                pointRadius: 0,

                // Aumenta o ponto quando o mouse passa sobre ele.
                pointHoverRadius: 5,

                // Define a área de detecção dos pontos.
                pointHitRadius: 10,

                // Impede que a linha atravesse janelas sem potência.
                spanGaps: false
            }]
        },
        options: {
            scales: {
                x: {
                    // Define o eixo horizontal como numérico.
                    type: "linear",

                    // Identifica o eixo do tempo.
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },
                y: {
                    // Identifica o eixo da potência.
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },

            // Permite localizar o ponto mais próximo do mouse.
            interaction: {
                mode: "nearest",
                intersect: false
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    });
}

// Desenha o gráfico da potência Beta do canal EEG Pz-Oz.
function desenharGraficoBetaPz(dados) {

    // Seleciona os registros do canal EEG Pz-Oz.
    const dadosCanal = dados["EEG Pz-Oz"];

    // Junta o tempo e a potência Beta de cada registro.
    const pontos = dadosCanal.map(registro => ({
        x: registro.tempo,
        y: registro.beta
    }));

    // Localiza o canvas onde o gráfico será desenhado.
    const canvas = document.getElementById("grafico-beta-pz");

    // Obtém o contexto de desenho do canvas.
    const contexto = canvas.getContext("2d");

    // Cria o gráfico utilizando a biblioteca Chart.js.
    registrarGrafico(contexto, {
        type: "line",
        data: {
            datasets: [{
                // Identifica a banda e o canal no gráfico.
                label: "Beta - EEG Pz-Oz",

                // Fornece os pontos com tempo e potência.
                data: pontos,

                // Não desenha um ponto em cada registro.
                pointRadius: 0,

                // Aumenta o ponto quando o mouse passa sobre ele.
                pointHoverRadius: 5,

                // Define a área de detecção dos pontos.
                pointHitRadius: 10,

                // Impede que a linha atravesse janelas sem potência.
                spanGaps: false
            }]
        },
        options: {
            scales: {
                // Configura o eixo horizontal para representar o tempo.
                x: {
                    type: "linear",
                    title: {
                        display: true,
                        text: "Tempo (segundos)"
                    }
                },

                // Configura o eixo vertical para representar a potência.
                y: {
                    title: {
                        display: true,
                        text: "Potência (µV²)"
                    }
                }
            },

            // Permite localizar o ponto mais próximo do mouse.
            interaction: {
                mode: "nearest",
                intersect: false
            },
            plugins: {
                // configura a legenda que mostra delta e o quadradinho azul
                legend: {
                    labels: {
                        font: {
                            size: 24
                        },
                        //  tamanho quadradinho
                        boxWidth: 50,
                        boxHeight: 24,
                        // espaçamento da legenda
                        padding: 15
                    }
                }
            }
        }
    });
}

// Carrega os dados e inicia a visualização somente após validação do carregamento.
async function iniciar() {
    if (temporizadorJanelas !== null) {
        clearInterval(temporizadorJanelas);
        temporizadorJanelas = null;
    }
    destruirGraficos();

    try {
        await carregar();
    } catch (erro) {
        mostrarFalhaCarregamento(erro);
        console.error("Falha ao iniciar a interface:", erro);
        return;
    }

    if (janelas.length === 0) {
        mostrarListaVazia();
        return;
    }

    posicao = 0;
    const dadosGrafico = organizarDadosGrafico();
    console.log("Registros Fpz-Cz:", dadosGrafico["EEG Fpz-Cz"].length);
    console.log("Registros Pz-Oz:", dadosGrafico["EEG Pz-Oz"].length);
    console.log(
        "Janelas sem Delta:",
        dadosGrafico["EEG Fpz-Cz"].filter(registro => registro.delta === null).length
    );

    desenharGraficoDelta(dadosGrafico);
    desenharGraficoTheta(dadosGrafico);
    desenharGraficoAlfa(dadosGrafico);
    desenharGraficoBeta(dadosGrafico);
    desenharGraficoDeltaPz(dadosGrafico);
    desenharGraficoThetaPz(dadosGrafico);
    desenharGraficoAlfaPz(dadosGrafico);
    desenharGraficoBetaPz(dadosGrafico);

    mostrar(janelas[0]);

    // O timer só começa depois de um carregamento válido com janelas disponíveis.
    if (temporizadorJanelas === null) {
        temporizadorJanelas = setInterval(() => {
            posicao = (posicao + 1) % janelas.length;
            mostrar(janelas[posicao]);
        }, 3000);
    }
}
iniciar();
