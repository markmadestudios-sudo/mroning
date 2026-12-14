# Morning leads

The owner is a young entrepreneur based in Sitges (Barcelona). They find local businesses with no website, build one, and phone the business to sell it. Calls are in **Spanish**.

**Daily job:** at least 10 verified, never-repeated leads in `leads\leads-YYYY-MM-DD.xlsx`. Niche does not matter. Follow the **`daily-leads`** skill (`.claude\skills\daily-leads\SKILL.md`); it holds the search, verification and no-duplicate rules.

## Call script (DRAFT - replace with your own words)
**Apertura:** "Hola, buenos días. Soy [nombre], de Sitges. ¿Hablo con la persona que lleva [negocio]? Es un minuto."

**El motivo:** "Les he buscado en Google y no he encontrado una página web propia. ¿Es así?"

**Por qué la necesitan:** "Cuando alguien busca [tipo de negocio] en [pueblo], quiere ver horarios, precios, fotos y cómo contactar. Si no lo encuentra, es fácil que llame al siguiente."

**Objeciones**
- "Ya tengo Instagram": "Perfecto, y la web no lo sustituye. Sirve para quien busca en Google y no le conoce todavía."
- "Me va bien con el boca a boca": "Seguro. La web es para que a quien se lo recomiendan pueda comprobarlo y llamarle."
- "Es caro": "Antes de hablar de precio, ¿le enseño un ejemplo hecho para su negocio y decide si le gusta?"

**Cierre:** "¿Le paso un ejemplo por WhatsApp o me acerco cinco minutos? ¿Qué le viene mejor?"

## Calling rules
- Anyone who says not to call again goes into `do_not_call.csv` (`date,name,phone`).
- Spain restricts unsolicited sales calls. Call business numbers, say who you are and why, and stop if asked.
