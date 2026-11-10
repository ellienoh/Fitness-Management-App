function localDateTime(value) {
  return value ? value.slice(0, 16) : '';
}

function exerciseTime(value) {
  return value ? value.split('T').at(-1).slice(0, 5) : '';
}

export { localDateTime, exerciseTime };
