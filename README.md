# Is my shoe size really there?

This is the code from the **Learning with Max** video. You type your shoe size, and a small Python program checks which shoes you can really buy in that size.

<!-- After publishing: add the link to the video here. -->

![The website: one shoe you can buy in size 8](pictures/website.png)

You get two things, and both run only on your own computer:

- **A practice store.** The shop, the shoes and the prices are made up. Nothing is for sale, so you can't break anything.
- **The shoe size website** that Mia uses at the end of the video.

It is all Python, plus a little HTML for the pages. You need Python 3.10 or newer and one small package called `requests`.

## Set it up

### 1. Get Python

Download it from [python.org/downloads](https://www.python.org/downloads/) and install it. It's free.

Then open a terminal and check that it works.

- **Windows:** open the Start menu, type `Terminal` and press Enter. Then type:

  ```
  python --version
  ```

- **Mac:** press Command + Space, type `Terminal` and press Enter. Then type:

  ```
  python3 --version
  ```

You should see a number like `Python 3.15.3`.

> **On a Mac,** type `python3` everywhere this page says `python`.

### 2. Get this code

At the top of this page, click the green **Code** button, then **Download ZIP**. Unzip it, and open the folder until you see `start.py`.

### 3. Open a terminal in that folder

- **Windows 11:** right-click an empty spot in the folder and choose **Open in Terminal**.
- **Mac:** type `cd`, then a space, drag the folder into the Terminal window and press Enter.

### 4. Install the one package

```
python -m pip install requests
```

### 5. Start it

```
python start.py
```

Two pages open in your browser: the store and the size website. Type `8` in the size website and press the button. It should find one shoe, the Women's Varsity.

Press **Ctrl + C** in the terminal to stop.

## Follow along with the video

![The practice store: the shoe is there, but size 8 is out of stock](pictures/store.png)

**In the video the store's address is `shopshoes.test`. On your computer it is `localhost:8080`.** Everything after that part stays the same.

Start only the store, and leave that terminal open:

```
python store.py
```

Now open a second terminal in the same folder for the commands below.

| In the video | On your computer |
| --- | --- |
| Open the store (0:28) | Go to [localhost:8080](http://localhost:8080) |
| Open Mia's shoe in size 8 (0:53) | [localhost:8080/products/womens-city-runner-black?size=8](http://localhost:8080/products/womens-city-runner-black?size=8) |
| Take away `?size=8` and add `.js` (1:15) | [localhost:8080/products/womens-city-runner-black.js](http://localhost:8080/products/womens-city-runner-black.js) |
| Look at the request (2:14) | Right-click the page, choose **Inspect**, then **Network**, and reload |
| Check one shoe with Python (6:12) | `python steps/1_check_size.py` |
| Check the whole list (7:43) | `python steps/2_check_all.py` |
| Start the website (8:53) | `python app/server.py`, then go to [localhost:8000](http://localhost:8000) |

## What is in here

| File | What it is |
| --- | --- |
| `start.py` | Starts the store and the website together |
| `store.py` | The practice store |
| `steps/` | The programs from the video, one step at a time |
| `check_size.py` | The final version: it also gives the name and the price |
| `shoes.txt` | The nine shoes it checks |
| `app/` | The website, built by an AI agent |
| `PROMPT.txt` | The whole prompt the agent got |

## Try it yourself

1. In `steps/1_check_size.py`, change the `"8"` to `"5"`. What will it print?
2. Add `womens-day-runner-navy` as a new line in `shoes.txt` and search for size 8 again.
3. Stop the store with Ctrl + C, but keep the website running. What does the website say now?

## If something goes wrong

| You see | Do this |
| --- | --- |
| `python` is not found, or the Microsoft Store opens | Close the terminal, open a new one and try `py` instead of `python`. If that fails too, install Python again from step 1. |
| `No module named 'requests'` | Do step 4 again, in the same terminal. |
| `can't open file ... start.py` | The terminal is in another folder. Do step 3 again. |
| `Connection refused`, or "The store didn't answer" | The store isn't running. Start it with `python store.py`. |
| `address already in use` | It is already running in another terminal. Stop that one with Ctrl + C. |

## Can I use this on a real store?

Not like this. Adding `.js` works here because the practice store is built like a Shopify store. Other stores may not answer at all, and many don't allow programs to read their pages. For a real project, use the official way a store offers, and follow its rules.

## License

You may use, change and share this code. See [LICENSE](LICENSE).
