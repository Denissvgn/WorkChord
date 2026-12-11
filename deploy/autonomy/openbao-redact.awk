# Run before OpenBao's startup banner reaches Docker's logging driver.
{
    sub(/(Unseal Key( [0-9]+)?|Root Token):[[:space:]]*.*/, "[credential redacted]")
    print
    fflush()
}
