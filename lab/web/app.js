// The practice page: sign in, book, ask. A change to a booking always needs the Yes button.
const find = (id) => document.getElementById(id);
const say = (text) => { find("say").textContent = text; };
let config = null, token = "", change = null; // kept in memory only, so they are gone when the page closes

function line(text, me) {
  const p = document.createElement("p");
  p.textContent = text; // never innerHTML: the answer comes from a model
  if (me) p.className = "me";
  find("talk").append(p);
}

async function send(path, data) {
  const buttons = document.querySelectorAll("#app button");
  buttons.forEach((b) => { b.disabled = true; });
  try {
    const answer = await fetch(config.api + path, {
      method: "POST",
      headers: { "content-type": "application/json", authorization: `Bearer ${token}` },
      body: JSON.stringify(data),
    });
    if (answer.status === 401) return { text: "Your sign-in has ended. Load the page again." };
    const body = await answer.json();
    return typeof body.text === "string" ? body : { text: "Something went wrong on our side. Please call 555-0100." };
  } catch {
    return { text: "We could not reach the clinic. Please try again." };
  } finally {
    buttons.forEach((b) => { b.disabled = false; });
  }
}

function show(answer) {
  line(answer.text + (answer.sources?.length ? ` (Source: ${answer.sources.join(", ")})` : ""));
  change = answer.change ?? null;
  find("confirm").hidden = change === null;
}

find("sign-in").addEventListener("submit", async (event) => {
  event.preventDefault();
  const password = find("password");
  try {
    const answer = await fetch(`https://cognito-idp.${config.region}.amazonaws.com/`, {
      method: "POST",
      headers: { "content-type": "application/x-amz-json-1.1", "x-amz-target": "AWSCognitoIdentityProviderService.InitiateAuth" },
      body: JSON.stringify({ AuthFlow: "USER_PASSWORD_AUTH", ClientId: config.client, AuthParameters: { USERNAME: find("name").value, PASSWORD: password.value } }),
    });
    token = answer.ok ? (await answer.json()).AuthenticationResult?.AccessToken ?? "" : "";
  } catch { token = ""; }
  password.value = "";
  find("app").hidden = token === "";
  find("sign-in").hidden = token !== "";
  say(token ? "You are signed in." : "The name or password is not right.");
});

find("booking").addEventListener("submit", async (event) => {
  event.preventDefault();
  say((await send("/bookings", { clinic: find("clinic").value, slot: find("slot").value })).text);
});

find("ask").addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = find("question").value.trim();
  if (!question) return;
  find("question").value = "";
  find("confirm").hidden = true;
  line(question, true);
  say("One moment...");
  show(await send("/ask", { question }));
  say("");
});

find("yes").addEventListener("click", async () => { const yes = change; find("confirm").hidden = true; line("Yes", true); show(await send("/ask", { yes })); });
find("no").addEventListener("click", () => { change = null; find("confirm").hidden = true; line("No", true); line("Nothing has changed."); });

fetch("config.json").then((r) => (r.ok ? r.json() : Promise.reject())).then((c) => { config = c; }).catch(() => say("config.json is missing. Run: source names.sh"));
