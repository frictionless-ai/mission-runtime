# Reddit gold-pair sources

Collected 2026-08-14. Firecrawl + Tavily found candidate threads; live
`reddit.com` JSON/HTML was 403. Post and comment bodies were read from the
Arctic Shift archive for those same permalinks, then paraphrased into
`pairs.json` (no verbatim dumps, no usernames).

## How a pair is graded

- `lazy_message` = short form of the OP's request (source).
- `must_preserve` = tokens in the intersection of OP intent and the rewrite
  (what any faithful compiler / prompt-engineer payload must keep).
- `optional_gold_improvements` = tokens the commenter added that the OP did
  not ask for. The compiler must **not** invent these (invariant I1).
- The tracer asserts the live handoff shape: `prompt-engineer` receives only
  an ExecutionContract, plus `target_model` only when the caller set one;
  `executor` receives only
  `compiled_prompt` + `execution_hints`.

## Threads used

| Pair id | Thread | What was taken |
|---|---|---|
| `reddit-tiktok-ideas` | [how can i improve this prompt??](https://www.reddit.com/r/PromptEngineering/comments/1i69gjw/how_can_i_improve_this_prompt/) | OP: 10 TikTok ideas + hashtags + Gen Alpha. Gold comment: Enhanced Prompt keeping the count and tags. 15-ideas / slang extras are optional. |
| `reddit-make-it-better`, `reddit-fix-this`, `reddit-clean-this-up`, `reddit-explain-better`, `reddit-dm-better` | [Stop telling ChatGPT to “Make it better”](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1oncelf/stop_telling_chatgpt_to_make_it_better_it_doesnt/) | OP lists lazy phrases and a structured rewrite for each. Comments did not supply better prompts, so gold is the OP rewrite intersection. |
| `reddit-mj-cross-stitch` | [How can I improve this prompt to make every image follow the style of the third?](https://www.reddit.com/r/midjourney/comments/11tqipf/how_can_i_improve_this_prompt_to_make_every_image/) | True one-liner. Gold comment pasted a full Midjourney prompt; `--no mock-up` / garden / flatlay are extras. |
| `reddit-rate-plan-calc` | [How can I improve this prompt. Getting different answers](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1dyd69q/how_can_i_improve_this_prompt_getting_different/) | OP: annual cost of a 2000W device under two rate plans. Best comment restated the rates; "text and graphics" is optional. |
| `reddit-adhd-gateway` | [refine the “5-Minute Gateway” prompt](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1s8l7zs/can_you_help_me_refine_the_5minute_gateway_prompt/) | OP: ADHD paralysis + spoken phrase. Top-scored comment is a tight compression; the adaptive-engine rewrite is a different product. |
| `reddit-fiction-rating` | [How can I improve this prompt?](https://www.reddit.com/r/PromptEngineering/comments/1fmw2mf/how_can_i_improve_this_prompt/) | OP: 1.0–5.0 fiction rubric. Comment wrapped the same contract in instruction headings. |
| `reddit-youtube-script` | [GPT4 can't cope… improve my prompt](https://www.reddit.com/r/ChatGPT/comments/125kezp/gpt4_cant_cope_with_what_im_asking_please_help_me/) | OP: staged YouTube factory (SCRIPT/GUIDELINES/TITLE/WRITE, 1400–1500). Comment cleaned the same control tokens. |
| `reddit-malay-review` | [Feedback for this ChatGPT Prompt](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1l3qf55/i_am_looking_for_feedback_for_this_chatgpt_prompt/) | OP: Malaysian Malay product-review storyboard. In-thread refined prompt keeps language + product slot; Cialdini is extra. |
| `reddit-spotify-playlist` | [refine my Google Gemini prompt for music](https://www.reddit.com/r/PromptEngineering/comments/1h67ahy/help_me_refine_my_google_gemini_prompt_for_music/) | OP: Spotify JSON playlist. Enhanced Prompt keeps schema; popularity&lt;50 is extra. |
| `reddit-godot-gdextension` | [refine a ChatGPT plus prompt](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1ifqu7g/how_to_refine_a_chatgpt_plus_prompt_to_reduce/) | OP: Godot 4.3 GDExtension C++ rules. Modular rewrites keep namespace / has_node; few-shot/CoT are extras. |
| `reddit-eu-smallcaps` | [I like to make a better prompt](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1jhwtv5/i_like_to_make_a_better_prompt_can_use_some_help/) | OP: European small-cap screen. In-thread modular rewrite keeps €1B + 7 countries + 4%. Notion-only comments ignored. |
| `reddit-achilles-book` | [Improve this prompt?](https://www.reddit.com/r/PromptEngineering/comments/1oxzign/improve_this_prompt/) | OP: two-angle book/program pick, ≥20 options. Score-3 rewrite keeps that contract; 30–90 day plan is extra. |
| `reddit-product-description` | [Improve This Product Description Prompt?](https://www.reddit.com/r/ChatGPTPromptGenius/comments/14w0r3h/improve_this_product_description_prompt/) | OP already had tone/length. Top comment added Yoast; that tool name is optional. |

## Threads inspected and not used as gold

- [Please rate my prompt](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1n4owg4/please_rate_my_prompt/) — already-long viral-creator prompt; no rewrite comment.
- [help requested improving my resume/job prompt](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1iwbhk2/help_requested_improving_my_resumejob_prompt/) — 0 comments.
- [how to improve flight search prompt](https://www.reddit.com/r/PromptEngineering/comments/18b8wfb/how_to_improve_flight_search_prompt/) — short lazy OP, no rewrite comments.
- [Want help crafting powerful prompts, drop me your…](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1jrmy22/want_help_crafting_powerful_prompts_drop_me_your/) — inverted polarity (lazy asks are comments; gold is OP replies). Not used.
- [I build a prompt that can make any prompt 10x better](https://www.reddit.com/r/ChatGPTPromptGenius/comments/1ktjk0p/i_build_a_prompt_that_can_make_any_prompt_10x/) — meta optimizer; no OP lazy source.
- Most generic Firecrawl/Tavily hits for `"improve this prompt"` on r/ChatGPTPromptGenius were share-a-genius-prompt posts, not critique threads.

## How to add a pair

1. Find a thread where the OP pastes a weak prompt and a comment rewrites it.
2. Put the **lazy user intent** in `lazy_message` (short). Bind referents in `session_context`.
3. `must_preserve` = tokens in the intersection of OP intent and the rewrite.
4. `optional_gold_improvements` = tokens the commenter added that the user did not ask for.
5. Link the thread in this file and in the pair's `source` object.
6. Re-run `python3 -m unittest evals.test_subagent_dispatch -v` and
   `python3 evals/run_trace.py --all`.
