# Optional HTTPS demo on Hugging Face Spaces

1. Create a **public Docker Space** in the Hugging Face account you want to use for judging. Choose the blank Docker template.
2. Clone the new Space to a separate directory. Copy this project's app source, Dockerfile, dependency file, and other Docker build inputs into that checkout, preserving their paths. Keep the Space's own Git metadata. Exclude local databases, recordings, virtual environments and secrets.
3. Put the following YAML at the very start of the **Space's** root README. Hugging Face builds the root Dockerfile and forwards HTTPS requests to the configured container port.

   ```yaml
   ---
   title: SochSaathi
   sdk: docker
   app_port: 3000
   ---
   ```

4. Commit and push the Space checkout to its Hugging Face remote. Leave optional API keys unset for the first build. If later enabling an integration, set its key in the Space's **Settings → Secrets**.
5. When the Space shows **Running**, open the app directly at its HTTPS app URL in a new browser tab. Allow microphone access and try the first question. Then decline microphone access in another browser session and complete the lesson using the text input.
6. Use a fictional learner when exercising the public demo. Verify the teacher view with the same session. Treat data on the Space's default filesystem as temporary across restarts. Share the direct HTTPS app URL after checking it in a signed-out browser.

The judges' required startup path remains `docker compose up --build` from the public GitHub repo, followed by opening `http://localhost:3000`. A separate Space checkout keeps deployment metadata out of that path.

See [Docker Spaces](https://huggingface.co/docs/hub/spaces-sdks-docker) and the [Space configuration reference](https://huggingface.co/docs/hub/spaces-config-reference).
