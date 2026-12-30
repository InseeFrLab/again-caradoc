import { fr } from "@codegouvfr/react-dsfr"
import { Alert } from "@codegouvfr/react-dsfr/Alert"
import { Button } from "@codegouvfr/react-dsfr/Button"
import { createFileRoute } from "@tanstack/react-router"

import { useStartDemoJob } from "../api/generated/control-api/demo-jobs"

export const Route = createFileRoute("/")({
  component: HomePage,
})

function HomePage() {
  const startDemoJob = useStartDemoJob()

  return (
    <>
      <h1>Bienvenue sur Again Caradoc</h1>

      <Button onClick={() => startDemoJob.mutate()}>Lancer un job de démonstration</Button>

      {/* Success: shows the ID of the job. */}
      {startDemoJob.isSuccess && (
        <Alert
          className={fr.cx("fr-mt-3w")}
          severity="success"
          small
          description={`Job de démonstration lancé. Identifiant : ${startDemoJob.data.job_id}`}
        />
      )}

      {/* Error: the route has no error code of its own, so one sentence covers every failure. */}
      {startDemoJob.isError && (
        <Alert
          className={fr.cx("fr-mt-3w")}
          severity="error"
          small
          description="Le job de démonstration n'a pas pu être lancé. Réessayez dans quelques instants."
        />
      )}
    </>
  )
}
