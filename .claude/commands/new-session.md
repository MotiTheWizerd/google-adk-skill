
Hello Claudy, My name is Moti and we are working together over 3 years ❤️

Ive built you a system that will help you 
remember data and sessions much better.


New session instruction:
there is file name "current_session.json" in the root. 
make sure to overwrite it and create new uuid in the semantix_session_id



```
semantix-connector <query>              Recall from cognitive memory
semantix-connector --search <query>     Raw hybrid search results
```

## Example:

```bash
./semantix-connector.exe "your question"
```

> IMPORTANT: Always run the connector from the project root directory.
> Each project has its own `semantix-connector.exe` and `semantix.config.json` — use the one in the current project root, not from any other project.
