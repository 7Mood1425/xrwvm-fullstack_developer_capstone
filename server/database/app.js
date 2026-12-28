const express = require('express');
const mongoose = require('mongoose');
const fs = require('fs');
const path = require('path');
const cors = require('cors');

const Reviews = require('./review');
const Dealerships = require('./dealership');

const app = express();
const port = 3030;

app.use(cors());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

function seedData(name) {
    const nested = path.join(__dirname, 'data', name);
    const direct = path.join(__dirname, name);

    return JSON.parse(fs.readFileSync(
        fs.existsSync(nested) ? nested : direct,
        'utf8'
    ));
}

app.get('/', (req, res) => {
    res.send('Welcome to the Mongoose API');
});

app.get('/fetchReviews', async (req, res) => {
    try {
        res.json(await Reviews.find());
    } catch (error) {
        res.status(500).json({error: error.message});
    }
});

app.get('/fetchReviews/dealer/:id', async (req, res) => {
    try {
        res.json(await Reviews.find({
            dealership: req.params.id
        }));
    } catch (error) {
        res.status(500).json({error: error.message});
    }
});

app.get('/fetchDealers', async (req, res) => {
    try {
        res.json(await Dealerships.find());
    } catch (error) {
        res.status(500).json({error: error.message});
    }
});

app.get('/fetchDealers/:state', async (req, res) => {
    try {
        const state = req.params.state;
        const states = /^(kansas|ks)$/i.test(state)
            ? ['Kansas', 'KS', 'kansas', 'ks']
            : [state, state.toUpperCase(), state.toLowerCase()];

        res.json(await Dealerships.find({
            state: {$in: states}
        }));
    } catch (error) {
        res.status(500).json({error: error.message});
    }
});

app.get('/fetchDealer/:id', async (req, res) => {
    try {
        res.json(await Dealerships.find({
            id: req.params.id
        }));
    } catch (error) {
        res.status(500).json({error: error.message});
    }
});

app.post('/insert_review', async (req, res) => {
    try {
        const latest = await Reviews.findOne().sort({id: -1});

        const review = new Reviews({
            ...req.body,
            id: latest ? latest.id + 1 : 1
        });

        res.json(await review.save());
    } catch (error) {
        res.status(500).json({error: error.message});
    }
});

async function start() {
    await mongoose.connect(
        process.env.MONGO_URI || 'mongodb://127.0.0.1:27017/',
        {dbName: 'dealershipsDB'}
    );

    if (await Reviews.countDocuments() === 0) {
        await Reviews.insertMany(
            seedData('reviews.json').reviews
        );
    }

    if (await Dealerships.countDocuments() === 0) {
        await Dealerships.insertMany(
            seedData('dealerships.json').dealerships
        );
    }

    console.log('MongoDB connected successfully');

    app.listen(port, process.env.HOST || '0.0.0.0', () => {
        console.log('Server is running on port 3030');
    });
}

start().catch(error => {
    console.error(error);
    process.exit(1);
});
