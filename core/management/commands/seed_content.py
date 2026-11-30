"""Carga el contenido inicial de Kanán.

Es idempotente y NO sobrescribe guías existentes: si ya editaste una guía en
el admin, volver a correr este comando no borra tus cambios. Para recargar
desde cero, elimina las guías en el admin y vuelve a ejecutarlo.

    python manage.py seed_content
"""

from django.core.management.base import BaseCommand
from django.db import transaction

from core.models import (
    Alert,
    Category,
    DirectoryContact,
    EmergencyLine,
    Guide,
    GuidePhase,
    GuideStep,
    GuideSymptom,
    GuideWarning,
    Shelter,
)


CATEGORIES = [
    {
        "name": "Fauna ponzoñosa",
        "slug": "fauna",
        "icon": "bug",
        "accent": "red",
        "description": "Alacrán, víbora, araña y abeja.",
        "order": 1,
    },
    {
        "name": "Clima y desastres",
        "slug": "clima",
        "icon": "waves",
        "accent": "blue",
        "description": "Inundación, huracán y corte de luz.",
        "order": 2,
    },
    {
        "name": "Primeros auxilios",
        "slug": "primeros-auxilios",
        "icon": "heart-pulse",
        "accent": "red",
        "description": "Hemorragias, RCP y atragantamiento.",
        "order": 3,
    },
    {
        "name": "Preparación",
        "slug": "preparacion",
        "icon": "backpack",
        "accent": "green",
        "description": "Mochila de 72 h y refugios.",
        "order": 4,
    },
]

CONTACTS = [
    {
        "name": "Centro de Salud Comunitario",
        "role": "Clínica rural y estabilización",
        "description": "Atención de urgencias, sala de choque básica y aplicación de sueros antiviperinos y faboterápicos para alacrán. Confirma la disponibilidad por teléfono antes de trasladar.",
        "phone": "555-0142",
        "tag": "URGENCIAS 24/7",
        "accent": "green",
        "icon": "hospital",
        "address": "Camino Ejidal s/n, cabecera municipal",
        "distance": "800 m",
        "hours": "24 horas",
        "available_24h": True,
        "order": 1,
    },
    {
        "name": "Protección Civil Municipal",
        "role": "Rescate y monitoreo climático",
        "description": "Respuesta a inundaciones, desbordes, cortes de camino y evaluación de daños. Reporta personas atrapadas o zonas en riesgo.",
        "phone": "555-0119",
        "tag": "DESASTRES Y EVACUACIÓN",
        "accent": "red",
        "icon": "alert-triangle",
        "address": "Base municipal de Protección Civil",
        "distance": "Centro",
        "hours": "24 horas",
        "available_24h": True,
        "order": 2,
    },
    {
        "name": "Bomberos y Fugas",
        "role": "Estación central de enlace",
        "description": "Incendios urbanos y forestales, fugas de gas LP y rescate vehicular. No intentes apagar un incendio de gas ni cortar una fuga por tu cuenta.",
        "phone": "555-0100",
        "tag": "INCENDIOS Y MATERIALES",
        "accent": "amber",
        "icon": "flame",
        "address": "Estación central",
        "hours": "24 horas",
        "available_24h": True,
        "order": 3,
    },
    {
        "name": "Brigada de Fauna Silvestre",
        "role": "Captura y reubicación segura",
        "description": "Remoción no letal de serpientes venenosas, panales de abejas africanizadas y rescate de animales en riesgo. No intentes capturar al animal.",
        "phone": "555-0188",
        "tag": "CONTROL DE FAUNA",
        "accent": "blue",
        "icon": "bug",
        "address": "Brigada municipal",
        "hours": "07:00 a 19:00",
        "available_24h": False,
        "order": 4,
    },
    {
        "name": "Respondientes Vecinales",
        "role": "Comité comunitario barrial",
        "description": "Vecinos capacitados en soporte vital básico, uso de DEA y camillaje. Primer contacto cuando la ambulancia tarda en llegar.",
        "phone": "555-0199",
        "tag": "RED CIUDADANA",
        "accent": "slate",
        "icon": "users",
        "address": "Comité de la colonia Centro",
        "hours": "Coordinación vecinal",
        "available_24h": False,
        "order": 5,
    },
    {
        "name": "Hospital Regional",
        "role": "Segundo nivel de atención",
        "description": "Valoración de especialidad, cirugía y traslados. Acude aquí si el centro de salud no puede estabilizar a la persona.",
        "phone": "555-0166",
        "tag": "HOSPITAL",
        "accent": "blue",
        "icon": "hospital",
        "address": "Carretera estatal km 12",
        "distance": "12 km",
        "hours": "24 horas",
        "available_24h": True,
        "order": 6,
    },
    {
        "name": "Radio Comunitaria",
        "role": "FM 91.5 · avisos de emergencia",
        "description": "Transmite alertas de protección civil, rutas de evacuación y refugios abiertos cuando fallan internet y telefonía de datos. Una radio de pilas funciona sin red.",
        "phone": "555-0177",
        "tag": "RADIO OFFLINE",
        "accent": "green",
        "icon": "radio",
        "address": "Cabina comunitaria",
        "hours": "Transmisión continua",
        "available_24h": True,
        "order": 7,
    },
    {
        "name": "Línea de Apoyo Emocional",
        "role": "Contención psicológica",
        "description": "Atención emocional gratuita para personas en crisis, duelo o desastre. Hablar también es parte de la respuesta.",
        "phone": "800-911-2000",
        "tag": "APOYO EMOCIONAL",
        "accent": "slate",
        "icon": "heart-pulse",
        "address": "Línea nacional",
        "hours": "24 horas",
        "available_24h": True,
        "order": 8,
    },
]

GUIDES = [
    {
        "category": "fauna",
        "title": "Picadura de alacrán",
        "slug": "picadura-de-alacran",
        "subtitle": "Centruroides",
        "summary": "Lava, inmoviliza y busca valoración médica. Nunca cortes, succiones ni apliques torniquete.",
        "kind": "first_aid",
        "risk": "critical",
        "icon": "bug",
        "keywords": "alacran, picadura, veneno, antiveneno, alacramyn, fauna, ponzona",
        "critical_note": "El manejo en los **primeros 15 minutos** reduce el riesgo. Mantén la calma, no hagas cortes y busca valoración médica.",
        "antidote_title": "Suero antialacrán (faboterápico)",
        "antidote_note": "Solo el personal de salud decide y aplica el antídoto. No intentes conseguirlo por tu cuenta ni lo administres en casa.",
        "antidote_stock": "Confirmar por teléfono",
        "antidote_contact": "Centro de Salud Comunitario",
        "is_featured": True,
        "order": 1,
        "steps": [
            {
                "kicker": "FASE INICIAL",
                "title": "Conserva la calma y lava la zona",
                "icon": "droplet",
                "body": "Lava con agua limpia y jabón neutro. **Inmoviliza la extremidad** para retrasar la difusión del veneno. Retira anillos, relojes o ropa ajustada antes de que aparezca inflamación.",
                "confirm_label": "Zona lavada e inmovilizada",
            },
            {
                "kicker": "MANEJO TÉRMICO",
                "title": "Aplica frío indirecto",
                "icon": "snowflake",
                "body": "Coloca un paño húmedo frío sobre la picadura durante **10 minutos**. Nunca pongas hielo directo sobre la piel: puede causar quemadura.",
                "confirm_label": "Compresa fría colocada",
            },
            {
                "kicker": "RECONOCIMIENTO",
                "title": "Identifica o fotografía al ejemplar",
                "icon": "camera",
                "body": "Solo si es seguro y sin arriesgarte: toma una foto nítida o memoriza el color y la forma. **No intentes capturarlo.**",
                "confirm_label": "Foto o descripción lista",
            },
            {
                "kicker": "EVALUACIÓN MÉDICA",
                "title": "Vigila los signos de alarma y llama",
                "icon": "alert-triangle",
                "body": "Si hay dificultad para respirar, dolor en el pecho, movimientos oculares involuntarios, salivación excesiva o visión borrosa, **llama al 911 de inmediato**. Niñas, niños, personas mayores y embarazadas deben valorarse siempre en un centro de salud.",
                "confirm_label": "Signos de alarma revisados",
                "is_critical": True,
            },
        ],
        "warnings": [
            "NO realizar incisiones ni cortes en la piel.",
            "NO intentar succionar el veneno con la boca.",
            "NO aplicar torniquetes ni ligaduras: pueden necrosar el tejido.",
            "NO ingerir alcohol, leche, ajos ni remedios caseros.",
            "NO automedicarse sin indicación médica.",
        ],
        "symptoms": [
            "Dificultad respiratoria o dolor en el pecho.",
            "Sensación de cuerpo extraño en la garganta.",
            "Movimientos oculares involuntarios o visión borrosa.",
            "Salivación excesiva e involuntaria.",
            "Sudoración intensa, vómito o debilidad súbita.",
        ],
    },
    {
        "category": "fauna",
        "title": "Mordedura de víbora",
        "slug": "mordedura-de-vibora",
        "subtitle": "Cascabel / nauyaca",
        "summary": "Inmoviliza la extremidad y traslada de inmediato. No cortes, no succiones y no apliques hielo.",
        "kind": "first_aid",
        "risk": "critical",
        "icon": "alert-triangle",
        "keywords": "vibora, serpiente, cascabel, nauyaca, mordedura, veneno, antiviperino, fauna",
        "critical_note": "Toda mordedura de víbora requiere valoración médica, aunque no haya dolor. **El traslado rápido es la prioridad.**",
        "antidote_title": "Suero antiviperino (faboterápico)",
        "antidote_note": "Debe aplicarlo personal de salud en un hospital o centro de estabilización. Anota la hora de la mordedura y avisa si hay sangrado o dificultad para respirar.",
        "antidote_stock": "Confirmar por teléfono",
        "antidote_contact": "Centro de Salud Comunitario",
        "order": 2,
        "steps": [
            {
                "kicker": "SEGURIDAD",
                "title": "Aléjate del animal",
                "icon": "arrow-left",
                "body": "Muévete a un lugar seguro. **No intentes capturar ni matar a la serpiente.** Una foto tomada desde lejos puede ayudar a identificar la especie, pero no vale el riesgo.",
                "confirm_label": "Persona alejada del animal",
            },
            {
                "kicker": "INMOVILIZACIÓN",
                "title": "Mantén la extremidad quieta",
                "icon": "shield-check",
                "body": "Coloca la zona afectada a la altura del corazón, sin elevarla ni bajarla. Retira anillos, pulseras, reloj y ropa ajustada **antes de que se inflame**.",
                "confirm_label": "Extremidad inmovilizada",
            },
            {
                "kicker": "LIMPIEZA",
                "title": "Lava con agua y jabón",
                "icon": "droplet",
                "body": "Cubre la mordedura con un apósito limpio y seco. **No cortes, no succiones y no apliques hielo.** No uses torniquete.",
                "confirm_label": "Herida cubierta",
            },
            {
                "kicker": "TRASLADO",
                "title": "Traslada de inmediato",
                "icon": "phone-call",
                "body": "Acude al centro de salud con atención 24 h. Anota la hora de la mordedura. **Llama al 911** si hay dificultad para respirar, sangrado que no se detiene o la persona pierde el conocimiento.",
                "confirm_label": "Traslado iniciado",
                "is_critical": True,
            },
        ],
        "warnings": [
            "NO aplicar torniquete ni ligadura.",
            "NO hacer cortes ni succionar el veneno.",
            "NO aplicar hielo directamente sobre la mordedura.",
            "NO dar alcohol, café ni bebidas energizantes.",
            "NO permitir que la persona camine o corra si se puede evitar.",
        ],
        "symptoms": [
            "Hinchazón que avanza rápidamente.",
            "Sangrado que no se detiene.",
            "Dificultad para respirar o tragar.",
            "Visión doble, náusea intensa o vómito.",
            "Desmayo, confusión o pulso muy débil.",
        ],
    },
    {
        "category": "fauna",
        "title": "Picadura de abeja o avispa",
        "slug": "picadura-de-abeja",
        "subtitle": "Reacción alérgica",
        "summary": "Retira el aguijón raspando, aplica frío y vigila signos de anafilaxia durante las siguientes horas.",
        "kind": "first_aid",
        "risk": "high",
        "icon": "wind",
        "keywords": "abeja, avispa, aguijon, picadura, alergia, anafilaxia, epinefrina, epipen",
        "critical_note": "Una reacción alérgica grave puede progresar en minutos. Si hay dificultad para respirar, **usa el autoinyector de epinefrina y llama al 911**.",
        "order": 3,
        "steps": [
            {
                "kicker": "RETIRO DEL AGUIJÓN",
                "title": "Raspa el aguijón",
                "icon": "camera",
                "body": "Retíralo raspando con el borde de una tarjeta o la uña. **No lo aprietes con pinzas**, porque puedes inyectar más veneno.",
                "confirm_label": "Aguijón retirado",
            },
            {
                "kicker": "LIMPIEZA Y FRÍO",
                "title": "Lava y aplica compresa fría",
                "icon": "snowflake",
                "body": "Lava con agua y jabón. Aplica un paño frío de **10 a 15 minutos** para reducir dolor e inflamación. Retira anillos si la mano se está hinchando.",
                "confirm_label": "Compresa fría aplicada",
            },
            {
                "kicker": "VIGILANCIA",
                "title": "Observa la reacción",
                "icon": "info",
                "body": "La mayoría de las reacciones son locales. Vigila durante las siguientes **2 horas**: ronchas generalizadas, hinchazón de labios o garganta, dificultad para respirar, vómito o mareo.",
                "confirm_label": "Reacción vigilada",
            },
            {
                "kicker": "ANAFILAXIA",
                "title": "Usa epinefrina y llama al 911",
                "icon": "alert-triangle",
                "body": "Si la persona tiene un autoinyector de epinefrina recetado, úsalo según las instrucciones y **llama al 911**. Acuéstala con las piernas elevadas; si respira con dificultad, déjala sentada. No la dejes sola.",
                "confirm_label": "Epinefrina aplicada y ayuda llamada",
                "is_critical": True,
            },
        ],
        "warnings": [
            "NO aprietes el aguijón con pinzas.",
            "NO rasques la zona ni apliques barro o remedios caseros.",
            "NO des medicamentos sin indicación médica.",
            "NO dejes sola a una persona con síntomas generales.",
        ],
        "symptoms": [
            "Ronchas o hinchazón en todo el cuerpo.",
            "Hinchazón de labios, lengua o garganta.",
            "Dificultad para respirar o hablar.",
            "Vómito, dolor abdominal o mareo.",
            "Sensación de desmayo o pérdida de conciencia.",
        ],
    },
    {
        "category": "primeros-auxilios",
        "title": "Hemorragia severa",
        "slug": "hemorragia-severa",
        "subtitle": "Control del sangrado",
        "summary": "Presiona directo y sin soltar. Usa torniquete solo si la vida corre peligro y anota la hora.",
        "kind": "first_aid",
        "risk": "critical",
        "icon": "droplet",
        "keywords": "hemorragia, sangrado, herida, presion, torniquete, primeros auxilios",
        "critical_note": "La presión directa sostenida detiene la mayoría de los sangrados. **No levantes la tela para revisar**: rompe el coágulo.",
        "call_label": "Llamar al 911",
        "order": 4,
        "steps": [
            {
                "kicker": "PROTECCIÓN",
                "title": "Ponte guantes si puedes",
                "icon": "shield-check",
                "body": "Usa guantes de látex o una bolsa limpia. Pide a la persona que se acueste y mantén la calma. Si hay un objeto clavado, **no lo retires**.",
                "confirm_label": "Guantes colocados",
            },
            {
                "kicker": "PRESIÓN DIRECTA",
                "title": "Presiona firme y sin soltar",
                "icon": "medical-cross",
                "body": "Coloca una gasa o tela limpia sobre la herida y presiona con fuerza **al menos 10 minutos sin levantar la mano**. Si la tela se empapa, añade otra encima; no la retires.",
                "confirm_label": "Presión directa aplicada",
            },
            {
                "kicker": "ELEVACIÓN",
                "title": "Eleva la extremidad",
                "icon": "arrow-left",
                "body": "Si no hay fractura, eleva el brazo o la pierna por encima del corazón mientras mantienes la presión. No muevas a la persona si sospechas lesión de columna.",
                "confirm_label": "Extremidad elevada",
            },
            {
                "kicker": "TORNIQUETE",
                "title": "Solo si peligra la vida",
                "icon": "alert-triangle",
                "body": "Si el sangrado no se detiene y hay riesgo de muerte, coloca un torniquete **5 a 7 cm arriba de la herida**, aprieta hasta que pare el sangrado y **anota la hora**. No lo aflojes. Llama al 911.",
                "confirm_label": "Torniquete colocado y hora anotada",
                "is_critical": True,
            },
        ],
        "warnings": [
            "NO retires objetos clavados en la herida.",
            "NO uses torniquete en cuello, cabeza o torso.",
            "NO aflojes ni retires el torniquete una vez colocado.",
            "NO apliques polvos, café ni tierra sobre la herida.",
            "NO des alimentos ni bebidas a una persona grave.",
        ],
        "symptoms": [
            "Piel pálida, fría y sudorosa.",
            "Pulso rápido y débil.",
            "Confusión, somnolencia o desmayo.",
            "Sed intensa.",
            "Sangrado que empapa la tela y no se detiene.",
        ],
    },
    {
        "category": "primeros-auxilios",
        "title": "RCP en adulto",
        "slug": "rcp-adulto",
        "subtitle": "Paro cardiorrespiratorio",
        "summary": "Llama, comprime fuerte y rápido: 100 a 120 por minuto, 5 a 6 cm de profundidad.",
        "kind": "first_aid",
        "risk": "critical",
        "icon": "heart-pulse",
        "keywords": "rcp, reanimacion, paro cardiaco, compresiones, dea, desfibrilador, primeros auxilios",
        "critical_note": "Si la persona no responde y no respira con normalidad, **actúa de inmediato**. Las compresiones son más importantes que las ventilaciones.",
        "call_label": "Llamar al 911",
        "order": 5,
        "steps": [
            {
                "kicker": "EVALÚA",
                "title": "Verifica respuesta y respiración",
                "icon": "info",
                "body": "Sacude los hombros y pregunta en voz alta. Observa si respira con normalidad durante **no más de 10 segundos**. Los jadeos no son respiración normal.",
                "confirm_label": "Respuesta y respiración evaluadas",
            },
            {
                "kicker": "PIDE AYUDA",
                "title": "Llama al 911 y pide un DEA",
                "icon": "phone-call",
                "body": "Activa el altavoz. Pide a otra persona que busque un desfibrilador externo automático (DEA). Si estás solo, llama primero y luego inicia compresiones.",
                "confirm_label": "911 llamado y DEA solicitado",
                "is_critical": True,
            },
            {
                "kicker": "COMPRESIONES",
                "title": "Comprime fuerte y rápido",
                "icon": "heart-pulse",
                "body": "Talón de la mano en el centro del pecho, la otra encima, brazos rectos. **5 a 6 cm de profundidad, 100 a 120 por minuto.** Permite que el pecho suba completo entre compresiones.",
                "confirm_label": "Compresiones iniciadas",
            },
            {
                "kicker": "VENTILACIONES",
                "title": "30 compresiones, 2 ventilaciones",
                "icon": "wind",
                "body": "Si estás capacitado, da 2 ventilaciones de 1 segundo después de cada 30 compresiones. Si no estás capacitado o no tienes barrera, **continúa solo con compresiones**.",
                "confirm_label": "Ciclos de RCP en curso",
            },
            {
                "kicker": "DEA",
                "title": "Usa el DEA en cuanto llegue",
                "icon": "battery",
                "body": "Enciéndelo y sigue sus instrucciones. No interrumpas las compresiones más de 10 segundos. Continúa hasta que llegue ayuda profesional o la persona respire.",
                "confirm_label": "DEA conectado",
                "is_critical": True,
            },
        ],
        "warnings": [
            "NO comprimas sobre las costillas ni la boca del estómago.",
            "NO interrumpas las compresiones para buscar pulso si no estás capacitado.",
            "NO des agua ni alimentos a una persona inconsciente.",
            "NO muevas a la persona si empieza a respirar, salvo que esté en peligro.",
        ],
    },
    {
        "category": "primeros-auxilios",
        "title": "Atragantamiento",
        "slug": "atragantamiento",
        "subtitle": "Maniobra de Heimlich",
        "summary": "Si puede toser, no interfieras. Alterna 5 golpes en la espalda y 5 compresiones abdominales.",
        "kind": "first_aid",
        "risk": "high",
        "icon": "shield-check",
        "keywords": "atragantamiento, ahogamiento, heimlich, comida, via aerea, primeros auxilios",
        "critical_note": "Si la persona puede toser con fuerza, **no interfieras**: la tos es el mejor mecanismo para expulsar el objeto.",
        "call_label": "Llamar al 911",
        "order": 6,
        "steps": [
            {
                "kicker": "EVALÚA",
                "title": "Pregunta: ¿te estás ahogando?",
                "icon": "info",
                "body": "Si puede toser con fuerza, hablar o respirar, anímala a toser y vigílala. Actúa solo si la tos es débil, no puede hablar o se pone azul.",
                "confirm_label": "Obstrucción evaluada",
            },
            {
                "kicker": "GOLPES",
                "title": "5 golpes entre los omóplatos",
                "icon": "arrow-left",
                "body": "Inclina a la persona hacia adelante y da **5 golpes firmes** con el talón de la mano entre los omóplatos. Revisa si expulsó el objeto.",
                "confirm_label": "5 golpes aplicados",
            },
            {
                "kicker": "HEIMLICH",
                "title": "5 compresiones abdominales",
                "icon": "medical-cross",
                "body": "Ponte detrás, rodea la cintura, coloca el puño sobre el ombligo y haz compresiones **hacia adentro y arriba**. Alterna 5 golpes y 5 compresiones hasta que expulse el objeto o llegue ayuda.",
                "confirm_label": "Compresiones aplicadas",
            },
            {
                "kicker": "AJUSTES",
                "title": "Embarazadas, obesidad y bebés",
                "icon": "alert-triangle",
                "body": "En embarazadas o personas con obesidad, comprime el pecho en lugar del abdomen. En bebés menores de 1 año, usa **5 golpes en la espalda y 5 compresiones en el pecho con dos dedos**. Llama al 911 si no expulsa el objeto.",
                "confirm_label": "Maniobra ajustada a la persona",
                "is_critical": True,
            },
        ],
        "warnings": [
            "NO metas los dedos a ciegas en la boca.",
            "NO des agua para 'empujar' el objeto.",
            "NO apliques Heimlich a un bebé menor de 1 año.",
            "NO dejes sola a la persona después de la maniobra: puede haber lesiones internas.",
        ],
    },
    {
        "category": "clima",
        "title": "Inundación repentina",
        "slug": "inundacion-repentina",
        "subtitle": "Crecida de río",
        "summary": "Sube a un lugar alto, no cruces agua en movimiento y sigue las indicaciones de Protección Civil.",
        "kind": "contingency",
        "risk": "critical",
        "icon": "waves",
        "keywords": "inundacion, lluvia, rio, crecida, evacuacion, refugio, agua, desastre, clima",
        "critical_note": "**Nunca cruces agua en movimiento.** 15 cm pueden derribar a un adulto; 30 cm pueden arrastrar un vehículo. El agua puede estar electrificada o tener alcantarillas abiertas.",
        "call_label": "Llamar a Protección Civil",
        "call_number": "555-0119",
        "order": 7,
        "phases": [
            {"slug": "antes", "label": "Antes", "short_label": "Resguardo", "order": 1},
            {"slug": "durante", "label": "Durante", "short_label": "Activo", "order": 2},
            {"slug": "despues", "label": "Después", "short_label": "Evaluación", "order": 3},
        ],
        "steps": [
            {
                "phase": "antes",
                "kicker": "PREPARACIÓN",
                "title": "Identifica la ruta y el refugio",
                "icon": "map-pin",
                "body": "Conoce la ruta más alta al refugio comunitario y practícala. Guarda documentos en una bolsa impermeable y ten lista la mochila de 72 h.",
                "confirm_label": "Ruta y refugio identificados",
            },
            {
                "phase": "antes",
                "kicker": "ALERTA",
                "title": "Escucha la radio y los avisos",
                "icon": "radio",
                "body": "Una radio de pilas en **FM 91.5** funciona sin internet ni datos. Si las autoridades piden evacuar, hazlo sin esperar a que el agua llegue.",
                "confirm_label": "Radio y avisos verificados",
            },
            {
                "phase": "antes",
                "kicker": "CASA",
                "title": "Protege lo esencial",
                "icon": "home",
                "body": "Desconecta la electricidad y cierra el gas si hay tiempo y es seguro. Sube medicamentos, agua y documentos a un lugar alto.",
                "confirm_label": "Servicios y pertenencias asegurados",
            },
            {
                "phase": "durante",
                "kicker": "DESCONEXIÓN",
                "title": "Baja el switch y cierra el gas",
                "icon": "siren",
                "body": "Corta la electricidad y cierra la llave maestra de gas LP **solo si puedes hacerlo en seco**. No toques instalaciones eléctricas mojadas ni cables caídos.",
                "confirm_label": "Electricidad y gas cerrados",
            },
            {
                "phase": "durante",
                "kicker": "REPLIEGUE",
                "title": "Sube a un lugar alto",
                "icon": "home",
                "body": "Evacúa a plantas altas o techos estructurales. En el exterior, dirígete al refugio en zona elevada. **No uses elevadores** y no regreses por pertenencias.",
                "confirm_label": "Persona en zona alta",
            },
            {
                "phase": "durante",
                "kicker": "NO CRUZAR",
                "title": "Nunca cruces corrientes de agua",
                "icon": "alert-triangle",
                "body": "**15 cm** de agua en movimiento derriban a un adulto; **30 cm** arrastran un vehículo. No camines, nades ni conduzcas por agua de inundación.",
                "confirm_label": "Ruta segura confirmada",
                "is_critical": True,
            },
            {
                "phase": "despues",
                "kicker": "REGRESO",
                "title": "Espera la indicación oficial",
                "icon": "clock",
                "body": "No regreses hasta que las autoridades lo permitan. Evita caminar entre escombros, cables caídos o agua estancada.",
                "confirm_label": "Regreso autorizado",
            },
            {
                "phase": "despues",
                "kicker": "AGUA Y ALIMENTOS",
                "title": "Consume solo agua segura",
                "icon": "droplet",
                "body": "No bebas agua de la llave ni comas alimentos que estuvieron en contacto con agua de inundación. Usa agua embotellada o hervida.",
                "confirm_label": "Agua y alimentos revisados",
            },
            {
                "phase": "despues",
                "kicker": "LIMPIEZA",
                "title": "Desinfecta y documenta daños",
                "icon": "shield-check",
                "body": "Usa guantes y botas. Lávate las manos con frecuencia. Toma fotos de los daños para el reporte comunitario y solicita apoyo a Protección Civil.",
                "confirm_label": "Daños documentados",
            },
        ],
        "warnings": [
            "NO cruces corrientes de agua, ni a pie ni en vehículo.",
            "NO toques cables caídos ni instalaciones eléctricas mojadas.",
            "NO bebas agua de la llave después de una inundación.",
            "NO enciendas gas ni electricidad si percibes olor a combustible.",
            "NO regreses a casa hasta que las autoridades lo indiquen.",
        ],
    },
    {
        "category": "preparacion",
        "title": "Mochila de emergencia 72 h",
        "slug": "mochila-72h",
        "subtitle": "Kit de supervivencia familiar",
        "summary": "Agua, alimentos, radio, botiquín, documentos y abrigo para tres días sin servicios.",
        "kind": "preparation",
        "risk": "info",
        "icon": "backpack",
        "keywords": "mochila, kit, 72 horas, emergencia, agua, radio, documentos, preparacion, suministros",
        "critical_note": "Revisa la mochila cada 6 meses y antes de la temporada de lluvias. Adapta el contenido a bebés, personas mayores, mascotas y medicamentos de uso diario.",
        "order": 8,
        "steps": [
            {
                "kicker": "AGUA",
                "title": "Tres litros por persona al día",
                "icon": "droplet",
                "body": "Incluye **al menos 3 litros por persona por día** para tres días, más agua para mascotas. Añade pastillas purificadoras o un filtro portátil.",
                "confirm_label": "Agua para 3 días",
            },
            {
                "kicker": "ALIMENTOS",
                "title": "Comida que no necesite cocción",
                "icon": "backpack",
                "body": "Enlatados, barras, frutos secos y alimentos listos para comer. Incluye **abrelatas manual** y revisa las fechas de caducidad.",
                "confirm_label": "Alimentos y abrelatas",
            },
            {
                "kicker": "RADIO Y LUZ",
                "title": "Radio de pilas y linterna",
                "icon": "radio",
                "body": "Radio FM de pilas o manivela, linterna, pilas de repuesto y una batería portátil cargada. La radio funciona cuando fallan internet y datos.",
                "confirm_label": "Radio, linterna y pilas",
            },
            {
                "kicker": "BOTIQUÍN",
                "title": "Botiquín y medicamentos",
                "icon": "medical-cross",
                "body": "Gasas, vendajes, cinta, guantes, antiséptico, tijeras, analgésicos y **medicamentos personales para 7 días**. Incluye la lista de alergias.",
                "confirm_label": "Botiquín completo",
            },
            {
                "kicker": "DOCUMENTOS",
                "title": "Copias en bolsa impermeable",
                "icon": "shield-check",
                "body": "Identificaciones, actas, pólizas, recetas y contactos de emergencia en una bolsa sellada. Incluye **efectivo en billetes pequeños**.",
                "confirm_label": "Documentos y efectivo",
            },
            {
                "kicker": "ABRIGO Y HERRAMIENTAS",
                "title": "Manta, silbato y multiherramienta",
                "icon": "wind",
                "body": "Manta térmica, ropa de cambio, impermeable, silbato, navaja multiusos, cuerda, bolsas de basura y artículos de higiene.",
                "confirm_label": "Abrigo y herramientas",
            },
        ],
        "warnings": [
            "NO incluyas alimentos vencidos ni latas abolladas.",
            "NO olvides los medicamentos de uso diario ni los de mascotas.",
            "NO guardes la mochila en un lugar de difícil acceso.",
        ],
    },
]


class Command(BaseCommand):
    help = "Carga categorías, guías, contactos, refugios y alertas iniciales."

    @transaction.atomic
    def handle(self, *args, **options):
        created = {"categories": 0, "guides": 0, "contacts": 0, "shelters": 0, "lines": 0}

        categories = {}
        for data in CATEGORIES:
            category, was_created = Category.objects.get_or_create(
                slug=data["slug"], defaults=data
            )
            categories[category.slug] = category
            created["categories"] += int(was_created)

        contacts = {}
        for data in CONTACTS:
            contact, was_created = DirectoryContact.objects.get_or_create(
                name=data["name"], defaults=data
            )
            contacts[contact.name] = contact
            created["contacts"] += int(was_created)

        for data in GUIDES:
            guide_data = {key: value for key, value in data.items() if key not in {"steps", "warnings", "symptoms", "phases"}}
            guide_data["category"] = categories[guide_data.pop("category")]
            contact_name = guide_data.pop("antidote_contact", None)
            if contact_name:
                guide_data["antidote_contact"] = contacts[contact_name]

            guide, was_created = Guide.objects.get_or_create(slug=data["slug"], defaults=guide_data)
            if not was_created:
                continue
            created["guides"] += 1

            phase_map = {}
            for phase_data in data.get("phases", []):
                phase, _ = GuidePhase.objects.get_or_create(
                    guide=guide, slug=phase_data["slug"], defaults=phase_data
                )
                phase_map[phase.slug] = phase

            for index, step_data in enumerate(data.get("steps", []), start=1):
                step_data = dict(step_data)
                phase_slug = step_data.pop("phase", None)
                GuideStep.objects.create(
                    guide=guide,
                    phase=phase_map.get(phase_slug),
                    order=step_data.pop("order", index),
                    **step_data,
                )

            for index, text in enumerate(data.get("warnings", []), start=1):
                GuideWarning.objects.create(guide=guide, order=index, text=text)

            for index, text in enumerate(data.get("symptoms", []), start=1):
                GuideSymptom.objects.create(guide=guide, order=index, text=text)

        for data in [
            {
                "label": "Emergencias nacionales",
                "number": "911",
                "description": "Policía, ambulancia y bomberos.",
                "is_primary": True,
                "order": 1,
            },
            {
                "label": "Protección Civil",
                "number": "555-0119",
                "description": "Inundaciones, evacuación y rescate.",
                "is_primary": False,
                "order": 2,
            },
            {
                "label": "Centro de Salud",
                "number": "555-0142",
                "description": "Urgencias y estabilización.",
                "is_primary": False,
                "order": 3,
            },
        ]:
            _, was_created = EmergencyLine.objects.get_or_create(
                number=data["number"], defaults=data
            )
            created["lines"] += int(was_created)

        shelters = [
            {
                "name": "Refugio Ejidal Los Sauces",
                "address": "Calle Principal s/n, Los Sauces",
                "elevation": "+18 m",
                "distance": "420 m al este",
                "notes": "Punto de reunión comunitario. Lleva agua, documentos y medicamentos. Abre al activarse la alerta.",
                "phone": "555-0199",
                "is_open": True,
                "order": 1,
            },
            {
                "name": "Escuela Primaria Benito Juárez",
                "address": "Av. Central 120, colonia Centro",
                "elevation": "+22 m",
                "distance": "900 m",
                "notes": "Salón de usos múltiples habilitado como refugio temporal. Capacidad aproximada: 80 personas.",
                "phone": "555-0119",
                "is_open": True,
                "order": 2,
            },
            {
                "name": "Iglesia San José",
                "address": "Plaza Principal s/n",
                "elevation": "+15 m",
                "distance": "1.2 km",
                "notes": "Refugio de apoyo. Confirma apertura con Protección Civil antes de trasladarte.",
                "phone": "555-0119",
                "is_open": True,
                "order": 3,
            },
        ]
        for data in shelters:
            _, was_created = Shelter.objects.get_or_create(name=data["name"], defaults=data)
            created["shelters"] += int(was_created)

        if not Alert.objects.exists():
            Alert.objects.create(
                title="Temporada de lluvias",
                message="Revisa tu ruta de evacuación y ten lista la mochila de 72 h. Si las autoridades piden evacuar, no esperes.",
                level="info",
                link_label="Ver plan de inundación",
                link_url="/guias/inundacion-repentina/",
                is_active=True,
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Contenido listo: "
                f"{created['categories']} categorías, {created['guides']} guías, "
                f"{created['contacts']} contactos, {created['shelters']} refugios y "
                f"{created['lines']} líneas nuevas."
            )
        )
