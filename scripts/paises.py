"""Names (pt-BR), continents, island ring and rules shared by the scripts."""

NOMES = dict(x.split("=") for x in """CN=China;KR=Coreia do Sul;KP=Coreia do Norte;MN=Mongólia;RU=Rússia;KG=Quirguistão;TJ=Tajiquistão
UZ=Uzbequistão;TM=Turcomenistão;KZ=Cazaquistão;AF=Afeganistão;NO=Noruega;SE=Suécia;FI=Finlândia;AZ=Azerbaijão;GE=Geórgia;AM=Armênia
IR=Irã;IQ=Iraque;TR=Turquia;SY=Síria;JO=Jordânia;PS=Palestina;IL=Israel;LB=Líbano;EG=Egito;EE=Estônia;LV=Letônia;LT=Lituânia;BY=Belarus
UA=Ucrânia;PL=Polônia;SK=Eslováquia;CZ=Tchéquia;MD=Moldávia;RO=Romênia;BG=Bulgária;GR=Grécia;MK=Macedônia do Norte;AL=Albânia;XK=Kosovo
ME=Montenegro;BA=Bósnia e Herzegovina;RS=Sérvia;HR=Croácia;SI=Eslovênia;HU=Hungria;AT=Áustria;DE=Alemanha;DK=Dinamarca;NL=Países Baixos
BE=Bélgica;LU=Luxemburgo;FR=França;CH=Suíça;LI=Liechtenstein;ES=Espanha;AD=Andorra;PT=Portugal;IT=Itália;SM=San Marino;VA=Vaticano
PK=Paquistão;NP=Nepal;BT=Butão;IN=Índia;BD=Bangladesh;MM=Mianmar;LA=Laos;VN=Vietnã;KH=Camboja;TH=Tailândia;MY=Malásia;BN=Brunei
ID=Indonésia;PG=Papua-Nova Guiné;TL=Timor-Leste;SG=Singapura;KW=Kuwait;SA=Arábia Saudita;QA=Catar;AE=Emirados Árabes;OM=Omã;YE=Iêmen
SD=Sudão;ER=Eritreia;DJ=Djibuti;ET=Etiópia;KE=Quênia;TZ=Tanzânia;MZ=Moçambique;ZA=África do Sul;SZ=Essuatíni;LS=Lesoto;MW=Malaui
UG=Uganda;RW=Ruanda;BI=Burundi;SS=Sudão do Sul;CF=República Centro-Africana;CD=República Democrática do Congo;ZM=Zâmbia;ZW=Zimbábue
BW=Botsuana;NA=Namíbia;AO=Angola;CG=República do Congo;GA=Gabão;GQ=Guiné Equatorial;CM=Camarões;LY=Líbia;TD=Chade;TN=Tunísia;DZ=Argélia
NE=Níger;MA=Marrocos;EH=Saara Ocidental;MR=Mauritânia;ML=Mali;GN=Guiné;SN=Senegal;GM=Gâmbia;SL=Serra Leoa;LR=Libéria;CI=Costa do Marfim
BF=Burkina Faso;GH=Gana;TG=Togo;BJ=Benin;NG=Nigéria;CA=Canadá;US=Estados Unidos;MX=México;BZ=Belize;GT=Guatemala;SV=El Salvador
NI=Nicarágua;CR=Costa Rica;CO=Colômbia;VE=Venezuela;GY=Guiana;SR=Suriname;BR=Brasil;UY=Uruguai;AR=Argentina;PY=Paraguai;PE=Peru
HN=Honduras;PA=Panamá;SO=Somália;MC=Mônaco;GW=Guiné-Bissau;BO=Bolívia;CL=Chile;EC=Equador;TO=Tonga;FJ=Fiji;VU=Vanuatu;SB=Ilhas Salomão
NZ=Nova Zelândia;AU=Austrália;LK=Sri Lanka;MV=Maldivas;BH=Bahrein;SC=Seicheles;KM=Comores;MU=Maurício;MG=Madagascar
ST=São Tomé e Príncipe;CV=Cabo Verde;TT=Trinidad e Tobago;GD=Granada;VC=São Vicente e Granadinas;BB=Barbados;LC=Santa Lúcia;DM=Dominica
AG=Antígua e Barbuda;KN=São Cristóvão e Névis;DO=República Dominicana;HT=Haiti;JM=Jamaica;CU=Cuba;BS=Bahamas;IS=Islândia;IE=Irlanda
GB=Reino Unido;MT=Malta;CY=Chipre;JP=Japão;TW=Taiwan;PH=Filipinas;PW=Palau;FM=Micronésia;MH=Ilhas Marshall;NR=Nauru;KI=Kiribati
TV=Tuvalu;WS=Samoa""".replace("\n", ";").split(";"))

CONTINENTES = {
    "Ásia": "CN KR KP MN KG TJ UZ TM KZ AF AZ GE AM IR IQ TR SY JO PS IL LB PK NP BT IN BD MM LA VN KH TH MY BN ID TL SG KW SA QA AE OM YE LK MV BH JP TW PH CY",
    "Europa": "RU NO SE FI EE LV LT BY UA PL SK CZ MD RO BG GR MK AL XK ME BA RS HR SI HU AT DE DK NL BE LU FR CH LI ES AD PT IT SM VA MC IS IE GB MT",
    "África": "EG SD ER DJ ET KE TZ MZ ZA SZ LS MW UG RW BI SS CF CD ZM ZW BW NA AO CG GA GQ CM LY TD TN DZ NE MA EH MR ML GN SN GM SL LR CI BF GH TG BJ NG SO GW SC KM MU MG ST CV",
    "Américas": "CA US MX BZ GT SV NI CR CO VE GY SR BR UY AR PY PE HN PA BO CL EC TT GD VC BB LC DM AG KN DO HT JM CU BS",
    "Oceania": "PG TO FJ VU SB NZ AU PW FM MH NR KI TV WS"}
CONT = {c: k for k, v in CONTINENTES.items() for c in v.split()}

HACHURADOS = {"XK", "TW", "EH"}  # territory outside the UN list, kept with hatching

# Clockwise from just right of the original top. "A|B" = shared island.
# Third field: what the piece stands for when it is not the country's main land.
ANEL = """TO FJ VU SB NZ AU SG LK MV BH SC KM MU MG ST CV TT GD VC BB LC FR|NL DM AG KN DO|HT JM CU BS CA|DK IS IE|GB MT
CY|GB JP TW PH PW FM MH NR KI TV WS""".split()
PECAS_ANEL = {("FR|NL", "FR"): "Saint-Martin (França)", ("FR|NL", "NL"): "Sint Maarten (Países Baixos)",
              ("CA|DK", "CA"): "Ilha Hans (Canadá)", ("CA|DK", "DK"): "Ilha Hans (Dinamarca)",
              ("CY|GB", "GB"): "Dhekelia (Reino Unido)"}

# Dependent territory -> sovereign, used for borders and for the ordinary map
SOBERANO = {"GF": "FR", "MF": "FR", "SX": "NL", "GI": "GB"}
# Borders absent from mledoze that the adopted rules create
EXTRA = {frozenset(("CA", "DK")): "Ilha Hans, dividida em 2022", frozenset(("CY", "GB")): "Dhekelia e Akrotiri"}
