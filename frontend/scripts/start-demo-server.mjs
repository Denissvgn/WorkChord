import process from 'node:process'
import { createServer, searchForWorkspaceRoot } from 'vite'

const [host, port, launchHeader, launchId, cacheDir] = process.argv.slice(2)
const server = await createServer({
  cacheDir,
  server: {
    host,
    port: Number(port),
    strictPort: true,
    open: false,
    headers: { [launchHeader]: launchId },
    // Each demo serves its own optimized dependencies from its data directory.
    fs: { allow: [searchForWorkspaceRoot(process.cwd()), cacheDir] },
  },
})

try {
  // The launcher announces the address after checking both servers.
  await server.listen()
} catch (error) {
  await server.close()
  throw error
}
