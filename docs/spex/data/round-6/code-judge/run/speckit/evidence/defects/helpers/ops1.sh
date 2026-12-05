# runs inside a throwaway backup container; no services reachable, so the pause call fails
export BACKUP_DIR=/tmp/b BACKUP_DB_PASSWORD=x
for d in 40 35 31; do
  s=$(date -d "@$(($(date +%s) - d * 86400))" '+%Y-%m-%dT020000'); mkdir -p $BACKUP_DIR/copies/$s
  for n in identity school billing messages; do echo data >$BACKUP_DIR/copies/$s/$n.dump; done
  touch $BACKUP_DIR/copies/$s/complete
done
echo '$ backup.sh list'; sh /ops/backup.sh list
echo '$ backup.sh now'; sh /ops/backup.sh now; echo "exit $?"
echo '$ backup.sh list'; sh /ops/backup.sh list
echo "copies left: $(ls $BACKUP_DIR/copies | wc -l)"; cat $BACKUP_DIR/status/status.json
