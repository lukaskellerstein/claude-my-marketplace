export PATH=/scripts:$PATH BACKUPS=/tmp/b2
mkdir -p $BACKUPS
for n in 1-before-import 2025-year-end keep-me; do
  echo "\$ backup.sh $n"; backup.sh $n; echo "[exit $?]"
  echo "\$ ls $BACKUPS"; ls $BACKUPS
done
