const AlertProto = {
    toString() {
        return `[${this.severity}] ${this.title}: ${this.message}`;
    },
};

function deepMerge(target, source) {
    for (const key of Object.keys(source)) {
        if (typeof source[key] === 'object' && source[key] !== null) {
            if (!target[key]) target[key] = {};
            deepMerge(target[key], source[key]);
        } else {
            target[key] = source[key];
        }
    }
    return target;
}

app.post('/alert', async (req, res) => {
    const { title, message, severity, webhookUrl } = req.body;

    if (!title || !message || !severity || !webhookUrl) {
        return res.status(400).render('home', {
            error: 'All fields (title, message, severity, webhookUrl) are required.',
        });
    }

    const alert = Object.create(AlertProto);
    deepMerge(alert, req.body);
    alert.createdAt = new Date().toISOString();
    ...
